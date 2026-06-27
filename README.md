# 🤖 Want to Build AI Assistant? — RAG App

A simple Retrieval-Augmented Generation (RAG) app. Upload a PDF, it gets chunked,
embedded, and stored in a local FAISS vector database. Then you can ask
questions and get answers grounded in that PDF — through a chatbot-style
Streamlit interface.

**Tools used:** Python, LangChain, Streamlit, FAISS (local vector store), OpenAI

---

## 1. Project structure

After following the steps below, your folder should look like this:

```
rag-app/
├── app.py
├── requirements.txt
├── .env              <-- you create this (real secrets, never committed)
├── .env.example      <-- template, safe to commit
└── .gitignore
```

---

## 2. Create the project folder

```bash
mkdir rag-app
cd rag-app
```

Put `app.py`, `requirements.txt`, `.env.example`, and `.gitignore` into this folder.

---

## 3. Create a virtual environment

A virtual environment keeps this project's packages isolated from the rest of
your system.

```bash
python -m venv venv
# (use 'python3' instead of 'python' if needed)
```

---

## 4. Activate the virtual environment

```bash
# macOS / Linux
source venv/bin/activate

# Windows (PowerShell)
venv\Scripts\Activate.ps1

# Windows (Command Prompt)
venv\Scripts\activate.bat
```

You'll see `(venv)` appear at the start of your terminal prompt once it's active.

---

## 5. Install the dependencies

```bash
pip install -r requirements.txt
```

This installs Streamlit, LangChain, the OpenAI integration, the PDF loader,
FAISS, and `python-dotenv` (which reads your `.env` file automatically).

---

## 6. Set up your `.env` file

Copy the template and fill in your real keys:

```bash
# macOS / Linux
cp .env.example .env

# Windows
copy .env.example .env
```

Open the new `.env` file and fill it in:

```env
OPENAI_API_KEY=sk-...your real OpenAI key...

LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=ls__...your real LangSmith key...
LANGCHAIN_PROJECT=rag-app
```

**Where to get each key:**

| Variable | Where to get it |
|---|---|
| `OPENAI_API_KEY` | [platform.openai.com/api-keys](https://platform.openai.com/api-keys) → Create new secret key |
| `LANGCHAIN_API_KEY` | [smith.langchain.com](https://smith.langchain.com) → Settings → API Keys |

**Notes:**
- `OPENAI_API_KEY` is **required** — the app won't start without it.
- The `LANGCHAIN_*` variables are **optional**. They enable LangSmith tracing,
  which lets you see every retrieval + LLM call your app makes in a nice
  dashboard at [smith.langchain.com](https://smith.langchain.com) — useful for
  debugging what chunks got retrieved for a given question.
- If you don't want tracing right now, just leave `LANGCHAIN_TRACING_V2=false`
  and skip the LangSmith key.
- **`.env` is listed in `.gitignore` — it will never be pushed to GitHub.**
  Only `.env.example` (with placeholder values) gets committed.

---

## 7. Run the app

```bash
streamlit run app.py
```

This opens the app in your browser at `http://localhost:8501`.

---

## 8. Use the app

1. In the sidebar, upload a PDF (e.g. `Building_AI_Assistants.pdf`).
2. Wait for **"Vector database ready ✅"** — this means the PDF has been
   loaded, split into chunks, embedded, and stored in FAISS.
3. Type a question in the chat box at the bottom, e.g.:
   *"What is the five-part markdown prompt structure?"*
4. The app retrieves the most relevant chunks from FAISS and asks the LLM
   to answer using only that content.

If tracing is on, open [smith.langchain.com](https://smith.langchain.com) to
see the full trace of each question — what was retrieved, what was sent to
the model, and the final answer.

---

## 9. Stop the app

Press `Ctrl + C` in the terminal, then deactivate the virtual environment:

```bash
deactivate
```

---

## 10. Push to GitHub (without leaking your keys)

```bash
git init
git add .
git status   # double-check .env is NOT listed here — only .env.example should be
git commit -m "Build RAG app with LangChain, FAISS, and Streamlit"
git branch -M main
git remote add origin <your-empty-github-repo-url>
git push -u origin main
```

If `git status` ever shows `.env`, **stop** — check that `.gitignore` is in the
same folder and that `.env` is spelled exactly right inside it.

---

## 11. Submit the assignment

- ✅ Push code to GitHub
- ✅ Share your GitHub repo link in WhatsApp
- ✅ Record a short screen capture of the app working and post it in the community
