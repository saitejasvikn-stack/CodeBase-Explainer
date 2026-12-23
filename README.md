<div align="center">

# 🔍 Codebase Explainer

### Understand any Python codebase. Just ask it.

Paste a GitHub link, ask in plain English, and see the code behind the answer.<br>
Runs on your own machine with a local model. No API key needed.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-RAG-1C3C3C?style=for-the-badge&logo=langchain&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-Agent-2F55D4?style=for-the-badge)
![Ollama](https://img.shields.io/badge/Ollama-Local_LLM-000000?style=for-the-badge&logo=ollama&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-UI-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)

</div>

---

## 💡 Why

Joining a new project means hours of searching through files to find where things happen. Codebase Explainer lets you ask instead, and shows you where to look so you can check the answer yourself.

## ✨ Features

| | |
|---|---|
| 🔗 **Any public Python repo** | Paste a link and it gets indexed |
| 🔁 **Self-correcting search** | Rewrites weak queries, up to 3 searches |
| 📄 **Traceable results** | Retrieved code with line numbers and GitHub links |
| 👀 **Visible agent steps** | Watch it search, check and answer |
| 🔒 **Local model** | Your questions are answered on your machine |

## 🧠 How it works

```mermaid
flowchart LR
    subgraph Indexing
        A[GitHub repo] --> B[Parse with Python ast] --> C[Embed with BGE] --> D[(Chroma)]
    end
    subgraph Agent
        Q[Question] --> R[Retrieve top 5] --> G{Relevant?}
        G -- no --> W[Rewrite query] --> R
        G -- yes, or 3rd try --> N[Answer and sources]
    end
    D --> R
```

1. **Ingest:** the repo is cloned and split into functions and classes, not arbitrary text blocks.
2. **Index:** each piece is embedded and stored with its file name and line numbers.
3. **Retrieve and check:** the agent fetches the closest matches and asks the model whether they help.
4. **Answer:** the model answers from that code, and the app lists what was searched.

## 🚀 Quick start

**You need:** Python 3.10+, [Git](https://git-scm.com) and [Ollama](https://ollama.com).

```bash
git clone https://github.com/saitejasvikn-stack/CodeBase-Explainer.git
cd CodeBase-Explainer
python -m venv venv
venv\Scripts\activate          # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
ollama pull qwen2.5:7b
streamlit run ui.py
```

Then paste a link (try `https://github.com/pallets/click`), click **Read this code** and ask away.

## 💬 Try asking

- How is colored text styled?
- How does the option decorator work?
- How does click define a command?

## 📈 Engineering note

Early searches kept returning test files instead of library code. Excluding tests, docs and examples cut the Click index from **1002 chunks to 224**.

## 🗂️ Project structure

```
├── ingest.py    # clone and split code
├── index.py     # embeddings and vector store
├── agent.py     # LangGraph agent
└── ui.py        # Streamlit app
```

## 🛣️ Roadmap

- [ ] Split large classes into methods
- [ ] Index the README for broad questions
- [ ] Measure retrieval accuracy on a test set
- [ ] Follow-up questions with memory
- [ ] Support more languages

## ⚠️ Current limitations

Python only, one repository at a time. Only top-level functions and classes are indexed, long ones are truncated, and a local model can make mistakes, so check the code shown.
