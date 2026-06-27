import os
import tempfile
import hashlib

from dotenv import load_dotenv
import streamlit as st
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

# ----------------------------------------------------------------------------
# Load environment variables from the local .env file (OPENAI_API_KEY,
# LANGCHAIN_TRACING_V2, LANGCHAIN_API_KEY, LANGCHAIN_PROJECT, etc.)
# This file is never committed to GitHub (see .gitignore).
# ----------------------------------------------------------------------------
load_dotenv()

# ----------------------------------------------------------------------------
# Page setup
# ----------------------------------------------------------------------------
st.set_page_config(page_title="Want to Build AI Assistant?", page_icon="🤖", layout="centered")
st.title("🤖 Want to Build AI Assistant?")
st.caption("Upload a PDF, then ask questions — answers are grounded in its content.")

# ----------------------------------------------------------------------------
# Step 1: Read API key from environment (never hard-code it)
# ----------------------------------------------------------------------------
if "OPENAI_API_KEY" not in os.environ:
    st.error("OPENAI_API_KEY environment variable is not set. Add it to your .env file.")
    st.stop()

# LangSmith tracing is optional — if these are set, every chain run is logged
# automatically to your LangSmith project for debugging. No code changes
# needed beyond having the env vars set.
if os.environ.get("LANGCHAIN_TRACING_V2") == "true":
    st.sidebar.success(f"🔍 LangSmith tracing ON — project: {os.environ.get('LANGCHAIN_PROJECT', 'default')}")

# ----------------------------------------------------------------------------
# Session state — keeps the vector DB and chat history alive between reruns
# ----------------------------------------------------------------------------
if "vectorstore" not in st.session_state:
    st.session_state.vectorstore = None
if "file_hash" not in st.session_state:
    st.session_state.file_hash = None
if "messages" not in st.session_state:
    st.session_state.messages = []


# ----------------------------------------------------------------------------
# Step 2: Build the vector DB — load PDF -> split -> embed -> store in FAISS
# ----------------------------------------------------------------------------
def build_vectorstore(uploaded_file):
    # Save the uploaded PDF to a temp file so PyPDFLoader can read it from disk
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        tmp.write(uploaded_file.read())
        tmp_path = tmp.name

    # Step 2a: Load the PDF
    loader = PyPDFLoader(tmp_path)
    documents = loader.load()
    os.remove(tmp_path)

    # Handle PDFs with no readable text (e.g. scanned images)
    if not any(doc.page_content.strip() for doc in documents):
        st.error("No readable text found in this PDF (it may be a scanned image). Try another file.")
        st.stop()

    # Step 2b: Split into overlapping chunks so context isn't cut off mid-sentence
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
    chunks = splitter.split_documents(documents)

    # Step 2c: Create embeddings and store them in a local FAISS vector DB
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
    vectorstore = FAISS.from_documents(chunks, embeddings)

    return vectorstore


# ----------------------------------------------------------------------------
# Sidebar — file upload + DB build status
# ----------------------------------------------------------------------------
with st.sidebar:
    st.header("📄 Upload your PDF")
    uploaded_file = st.file_uploader("Choose a PDF", type=["pdf"])

    if uploaded_file is not None:
        file_bytes = uploaded_file.getvalue()
        new_hash = hashlib.md5(file_bytes).hexdigest()

        # Only rebuild the vector DB if this is a genuinely NEW file.
        # This stops Streamlit from rebuilding it on every rerun/keystroke.
        if new_hash != st.session_state.file_hash:
            with st.spinner("Building vector database... this may take a moment"):
                uploaded_file.seek(0)
                st.session_state.vectorstore = build_vectorstore(uploaded_file)
                st.session_state.file_hash = new_hash
                st.session_state.messages = []  # fresh chat for a new document
            st.success("Vector database ready ✅")
        else:
            st.info("Using the already-built vector database for this file.")

# ----------------------------------------------------------------------------
# Step 3: Chat history display
# ----------------------------------------------------------------------------
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ----------------------------------------------------------------------------
# Step 4: Query box — only active once the vector DB is ready
# ----------------------------------------------------------------------------
if st.session_state.vectorstore is None:
    st.info("👈 Upload a PDF in the sidebar to get started.")
else:
    question = st.chat_input("Ask a question about your PDF...")
    if question:
        st.session_state.messages.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.markdown(question)

        # Retrieve the most relevant chunks and let the LLM answer using them
        llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
        retriever = st.session_state.vectorstore.as_retriever(search_kwargs={"k": 4})

        prompt = ChatPromptTemplate.from_template(
            "Answer the question using ONLY the context below. "
            "If the answer isn't in the context, say you don't know.\n\n"
            "Context:\n{context}\n\nQuestion: {question}"
        )
        qa_chain = prompt | llm

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                docs = retriever.invoke(question)
                context = "\n\n".join(doc.page_content for doc in docs)
                answer = qa_chain.invoke({"context": context, "question": question}).content
                st.markdown(answer)

        st.session_state.messages.append({"role": "assistant", "content": answer})