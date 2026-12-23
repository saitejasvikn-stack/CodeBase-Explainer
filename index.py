import sys
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from ingest import load_chunks

embeddings = HuggingFaceEmbeddings(model_name="BAAI/bge-small-en-v1.5")
db = Chroma(persist_directory="db", embedding_function=embeddings)

if __name__ == "__main__":
    chunks = load_chunks(sys.argv[1])
    db.reset_collection()
    db.add_texts(
        texts=[c["code"] for c in chunks],
        metadatas=[{"file": c["file"], "start": c["start"], "end": c["end"]} for c in chunks],
    )
    print("Indexed", len(chunks))