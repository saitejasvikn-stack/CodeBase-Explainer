import pathlib, re
import streamlit as st
from agent import app
from index import db
from ingest import load_chunks

st.set_page_config(page_title="Codebase Explainer", page_icon="🔍", layout="centered")
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@700&display=swap');
.stApp {background:#F7F9FF;}
header[data-testid="stHeader"] {background:transparent;}
h1,h2,h3 {font-family:'Bricolage Grotesque',sans-serif !important; color:#17234D;}
.hero {font-family:'Bricolage Grotesque',sans-serif; font-size:2.7rem; line-height:1.15; color:#17234D;}
.hero mark {background:linear-gradient(transparent 60%,#FFE66D 60%); color:inherit;}
.stButton button {border-radius:10px;}
</style>""", unsafe_allow_html=True)

saved = pathlib.Path("repo.txt")
repo = saved.read_text() if saved.exists() else ""
st.session_state.setdefault("chat", [])

def index_repo(url):
    url = url.strip().rstrip("/").removesuffix(".git")
    if not url.startswith("https://github.com/"):
        st.error("Paste a full link, like https://github.com/pallets/click")
        return
    try:
        with st.spinner("Downloading and reading the code..."):
            chunks = load_chunks(url)
            if not chunks:
                st.error("No Python code found. Try a Python repository.")
                return
            saved.unlink(missing_ok=True)
            db.reset_collection()
            for i in range(0, len(chunks), 1000):
                batch = chunks[i:i + 1000]
                db.add_texts([c["code"] for c in batch],
                             metadatas=[{k: c[k] for k in ("file", "start", "end")} for c in batch])
    except Exception as e:
        st.error(f"Couldn't read that repository. Check the link is public. ({e})")
        return
    saved.write_text(url)
    st.session_state.chat = []
    st.rerun()

def show(msg):
    with st.chat_message(msg["role"]):
        st.markdown(msg["text"])
        if msg.get("sources"):
            st.caption("Code the agent looked at (click to open)")
        for label, code in msg.get("sources", []):
            file, lines = label.rsplit(":", 1)
            start, end = lines.split("-")
            file = file.replace("\\", "/")
            with st.expander(f"📄 {file}, lines {start} to {end}"):
                st.code(code.strip(), language="python")
                st.markdown(f"[View on GitHub]({msg['repo']}/blob/HEAD/{file}#L{start}-L{end})")

st.markdown('<div class="hero">Understand any codebase.<br><mark>Just ask it.</mark></div>',
            unsafe_allow_html=True)
st.write("Paste a Python project's GitHub link, ask in plain English, "
         "and see the code behind the answer.")

with st.container(border=True):
    st.subheader("1. Paste a GitHub link")
    url = st.text_input("Link", value=repo, label_visibility="collapsed",
                        placeholder="https://github.com/owner/project")
    if st.button("Read this code", type="primary", use_container_width=True):
        index_repo(url)
    st.caption("No link handy? Try an example:")
    a, b = st.columns(2)
    if a.button("Click (command line tools)", use_container_width=True):
        index_repo("https://github.com/pallets/click")
    if b.button("Requests (web requests)", use_container_width=True):
        index_repo("https://github.com/psf/requests")
    if repo:
        st.success(f"Ready. You're now exploring {repo.split('github.com/')[-1]}")

picked = None
with st.container(border=True):
    st.subheader("2. Ask a question")
    if repo:
        st.write("Type in the box at the bottom, or tap one of these:")
        for text in ("What does this project do?",
                     "Where are errors handled?",
                     "What are the main classes?"):
            if st.button(text, use_container_width=True):
                picked = text
    else:
        st.info("Finish step 1 first. The question box will then unlock.")

for msg in st.session_state.chat:
    show(msg)

q = st.chat_input("Ask about the code", disabled=not repo) or picked
if q:
    st.session_state.chat.append({"role": "user", "text": q})
    show(st.session_state.chat[-1])
    result = {}
    names = {"retrieve": "Searched the code", "grade": "Checked the results",
             "rewrite": "Tried a better search", "answer": "Wrote the answer"}
    with st.status("Working on it...") as status:
        for step in app.stream({"question": q, "query": q, "tries": 0}, stream_mode="updates"):
            for name, update in step.items():
                st.write(f"✅ {names[name]}")
                result.update(update)
        status.update(label="Done. See how I got there", state="complete")
    parts = re.split(r"^\[(.+?:\d+-\d+)\]$", result["context"], flags=re.M)
    msg = {"role": "assistant", "repo": repo,
           "text": result["answer"].split("\n\nSearched sources:")[0],
           "sources": list(zip(parts[1::2], parts[2::2]))}
    st.session_state.chat.append(msg)
    show(msg)