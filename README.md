# activate virtual environment
source venv/bin/activate 

# run app
python -m flask run


# CV Evaluator

A prototype application that evaluates CVs against job requirements using RAG (Retrieval-Augmented Generation) and embeddings.

This project uses LangChain, ChromaDB, and OpenAI models to analyze how well a candidate matches a job description.

---

## 🚧 Status

This is a prototype and is actively being improved.  
The goal is to experiment with different evaluation strategies (LLMs, embeddings, scoring systems).

⚠️ Currently, the prototype supports evaluating CVs against **one single job**.  

---

## ⚙️ Tech Stack

- Python
- Flask
- LangChain
- ChromaDB (vector database)
- OpenAI API (optional)

---

## 🔧 Setup

### 1. Activate virtual environment

```bash
source venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

---

## 🔐 Environment variables

Create a `.env` file from the example:

```bash
cp .env.example .env
```

Then open `.env` and add your OpenAI API key:

```env
OPENAI_API_KEY=your_api_key_here
```

---

## 🚀 Run the app

```bash
python -m flask run
```

---

## 🧠 How it works

## 🧠 How it works

- CVs are split into chunks and stored in a vector database (ChromaDB)
- A job description is split into an array of small, LLM-friendly requirements (short phrases)
- These requirements are grouped into batches of 5
- For each batch:
  - A combined query is used to retrieve the most relevant CV chunks from ChromaDB
  - The batch is evaluated in a single LLM call
- This batching approach reduces the number of LLM calls while keeping the context size manageable
- Each requirement is scored (e.g. 0–2 scale based on evidence)
- Final score represents a percentage of how well the CV matches the job

---

## ⚠️ Notes

- `.env` is ignored (do not commit secrets)
- `chroma_db/` is ignored (local vector storage)
- First run may download models or embeddings

---