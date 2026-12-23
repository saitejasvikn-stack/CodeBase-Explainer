from typing import TypedDict
from langchain_ollama import ChatOllama
from langgraph.graph import StateGraph, START, END
from index import db

llm = ChatOllama(model="qwen2.5:7b", temperature=0, num_ctx=8192)

class State(TypedDict):
    question: str
    query: str
    context: str
    tries: int
    good: bool
    answer: str

def retrieve(s):
    docs = db.similarity_search(s["query"], k=5)
    context = "\n\n".join(
        f"[{d.metadata['file']}:{d.metadata['start']}-{d.metadata['end']}]\n{d.page_content[:2000]}"
        for d in docs)
    return {"context": context, "tries": s["tries"] + 1}

def grade(s):
    reply = llm.invoke(
        "Does this code help answer the question, even partly? Reply yes or no.\n"
        f"Question: {s['question']}\n\n{s['context']}")
    return {"good": reply.content.strip().lower().startswith("yes")}

def rewrite(s):
    reply = llm.invoke(
        f"Write a better code search query for: {s['question']}. Reply with the query only.")
    return {"query": reply.content}

def answer(s):
    reply = llm.invoke(
        "Answer the question using only the code below. "
        "If the answer isn't there, say you don't know.\n\n"
        f"{s['context']}\n\nQuestion: {s['question']}")
    sources = [line for line in s["context"].splitlines()
               if line.startswith("[src") and line.endswith("]")]
    return {"answer": reply.content + "\n\nSearched sources:\n" + "\n".join(sources)}
def route(s):
    return "answer" if s["good"] or s["tries"] >= 3 else "rewrite"

g = StateGraph(State)
for f in (retrieve, grade, rewrite, answer):
    g.add_node(f.__name__, f)
g.add_edge(START, "retrieve")
g.add_edge("retrieve", "grade")
g.add_conditional_edges("grade", route, ["answer", "rewrite"])
g.add_edge("rewrite", "retrieve")
g.add_edge("answer", END)
app = g.compile()

def ask(question):
    return app.invoke({"question": question, "query": question, "tries": 0})["answer"]

if __name__ == "__main__":
    q = input("Question: ")
    state = {"question": q, "query": q, "tries": 0}
    for step in app.stream(state, stream_mode="updates"):
        for name, update in step.items():
            print("Finished:", name, flush=True)
            if "answer" in update:
                print("\n" + update["answer"])