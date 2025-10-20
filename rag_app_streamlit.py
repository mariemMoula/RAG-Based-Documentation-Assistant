import os
import sys
from pathlib import Path
import streamlit as st
from dotenv import load_dotenv

# LangChain imports 
from langchain_unstructured import UnstructuredLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings  # <-- CHANGED: New package
from langchain_community.vectorstores import FAISS
from langchain_community.llms import Ollama
from langchain.chains import RetrievalQA

# --- Environment and Path setup  ---
sys.stdin.reconfigure(encoding='utf-8')
sys.stdout.reconfigure(encoding='utf-8')
load_dotenv()
DOCS_DIR = "docs"
VECTOR_INDEX_DIR = "vector_index"

# --- Function Definitions ---

@st.cache_resource
def load_documents():
    files = list(Path(DOCS_DIR).rglob("page.md"))
    if not files:
        raise ValueError("No page.md files found.")
    docs = []
    for file_path in files:
        docs.extend(UnstructuredLoader(file_path, mode="elements", strategy="fast", use_local_partition=True).load())
    return docs

@st.cache_resource
def create_vectorstore(_docs):
    splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=100)
    chunks = splitter.split_documents(_docs)
    
    embedding = HuggingFaceEmbeddings(model_name="BAAI/bge-small-en-v1.5")
    
    if Path(VECTOR_INDEX_DIR).exists():
        vectorstore = FAISS.load_local(VECTOR_INDEX_DIR, embedding, allow_dangerous_deserialization=True)
    else:
        vectorstore = FAISS.from_documents(chunks, embedding)
        vectorstore.save_local(VECTOR_INDEX_DIR)
    return vectorstore

@st.cache_resource
def load_llm():
    llm = Ollama(model="llama3")
    llm.invoke("Test connection")
    return llm

def create_qa_chain(vectorstore, llm):
    return RetrievalQA.from_chain_type(
        llm=llm,
        chain_type="stuff",
        retriever=vectorstore.as_retriever(search_kwargs={"k": 6, "score_threshold": 0.8}),
        return_source_documents=True
    )

# --- Streamlit UI  ---

st.set_page_config(page_title="Guepard RAG Q&A", layout="wide")
st.title("🦊 Guepard Documentation Q&A")

with st.spinner("Initializing components..."):
    docs = load_documents()
    vectorstore = create_vectorstore(docs)
    llm = load_llm()
    qa_chain = create_qa_chain(vectorstore, llm)

st.success("System ready! Ask your question below 👇")

query = st.text_input("Enter your question:")
if query:
    with st.spinner("Searching for the answer..."):
        try:
            result = qa_chain.invoke({"query": query})
            
            st.markdown(f"### ✅ Answer:\n{result['result']}")
            st.markdown("---")
            st.markdown("### 📚 Sources:")
            for i, doc in enumerate(result["source_documents"], 1):
                source = doc.metadata.get("source", "Unknown")
                st.markdown(f"**{i}.** `{source}`")
        except Exception as e:
            st.error(f"Error: {e}")