import sys
import os
import re
from pathlib import Path
from dotenv import load_dotenv
from langchain_community.document_loaders import TextLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter, MarkdownHeaderTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_community.llms import Ollama
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate
from langchain_core.runnables import RunnablePassthrough

# Ensure UTF-8 encoding
sys.stdin.reconfigure(encoding='utf-8')
sys.stdout.reconfigure(encoding='utf-8')

# Load environment variables
load_dotenv()

# Define paths
DOCS_DIR = "docs"
VECTOR_INDEX_DIR = "vector_index"

# 1. Preprocess and load Markdown files ===============================
def clean_markdown(content):
    """Remove code blocks and unnecessary syntax"""
    content = re.sub(r'```.*?```', '', content, flags=re.DOTALL)  # Remove code blocks
    content = re.sub(r'`[^`]+`', '', content)  # Remove inline code
    content = re.sub(r'!\[.*?\]\(.*?\)', '', content)  # Remove images
    content = re.sub(r'\n{3,}', '\n\n', content)  # Reduce excessive newlines
    return content.strip()

try:
    files = list(Path(DOCS_DIR).rglob("*.md"))
    if not files:
        raise ValueError(f"No Markdown files found in '{DOCS_DIR}' directory.")
    
    docs = []
    for file_path in files:
        print(f"Loading {file_path}")
        with open(file_path, 'r', encoding='utf-8') as f:
            raw_content = f.read()
        cleaned_content = clean_markdown(raw_content)
        # Create document with metadata
        docs.append({
            "page_content": cleaned_content,
            "metadata": {"source": str(file_path)}
        })
    print(f"Loaded {len(docs)} documents.")
except Exception as e:
    print(f"Error loading documents: {e}")
    exit(1)

# 2. Text splitting ==========================================
try:
    # First split by headers to preserve structure Recursive
    headers_to_split_on = [
        ("#", "Header 1"),
        ("##", "Header 2"),
        ("###", "Header 3"),
    ]
    markdown_splitter = MarkdownHeaderTextSplitter(
        headers_to_split_on=headers_to_split_on,
        strip_headers=False
    )
    header_splits = []
    for doc in docs:
        splits = markdown_splitter.split_text(doc["page_content"])
        for split in splits:
            # Preserve original source metadata
            split.metadata.update(doc["metadata"])
        header_splits.extend(splits)
    
    # Then split into smaller chunks
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=512,  # Reduced for better precision
        chunk_overlap=128,
        separators=["\n\n", "\n", ". ", " ", ""]  # Improved separators
    )
    chunks = text_splitter.split_documents(header_splits)
    print(f"Created {len(chunks)} chunks.")
except Exception as e:
    print(f"Error splitting documents: {e}")
    exit(1)

# 3. Embed with HuggingFaceEmbeddings model and storing them in vectorial DB ==========================================
try:
    #  powerful embedding model
    embedding = HuggingFaceEmbeddings(
        model_name="intfloat/multilingual-e5-large",
        model_kwargs={"device": "cpu"}  
    )
    
    if Path(VECTOR_INDEX_DIR).exists():
        print("Loading existing vector store...")
        vectorstore = FAISS.load_local(VECTOR_INDEX_DIR, embedding, allow_dangerous_deserialization=True)
    else:
        print("Creating new vector store...")
        vectorstore = FAISS.from_documents(chunks, embedding)
        vectorstore.save_local(VECTOR_INDEX_DIR)
    print("Vector store ready.")
except Exception as e:
    print(f"Error creating/loading vector store: {e}")
    exit(1)

# 4.  LLM setup (Ollama is a software app that allows us to run Meta llms)===============================================
try:
    llm = Ollama( 
        model="llama3",
        temperature=0.3,  # Reduce randomness (if it goes down  the response is more specific , and the llm won t use its entire knowledge)
        num_ctx=4096  # Larger context window
    )
    print("LLM initialized successfully.")
except Exception as e:
    print(f"Error initializing Ollama LLM: {e}")
    print("Ensure Ollama is running ('ollama serve') and 'llama3' model is pulled")
    exit(1)

# 5.  QA chain with strict prompt =============================
try:
    # Custom prompt to enforce context usage
    prompt_template = """
    <|begin_of_text|>
    <|start_header_id|>system<|end_header_id|>
    You are an expert technical assistant. Answer the question using ONLY the following context.
    If the answer isn't in the context, say "I don't have information about that".
    Do not speculate or make up answers.<|eot_id|>

    <|start_header_id|>user<|end_header_id|>
    Context: {context}

    Question: {question} 
    Answer: 
    """
    
    QA_PROMPT = PromptTemplate(
        template=prompt_template,
        input_variables=["context", "question"]
    )
    
    retriever = vectorstore.as_retriever(
        search_type="mmr",  # Use Max Marginal Relevance for diversity
        search_kwargs={
            "k": 6,  # Increase retrieved chunks
            "score_threshold": 0.5  # Lower threshold
        }
    )
    
    qa_chain = (
        {"context": retriever, "question": RunnablePassthrough()}
        | QA_PROMPT
        | llm
    )
    print("QA chain initialized.")
except Exception as e:
    print(f"Error creating QA chain: {e}")
    exit(1)

# 6. Interactive QA with source verification ==========================
print("\nWelcome to Enhanced Documentation Q&A!")
print("Type your question or 'exit' to quit.")
while True:
    try:
        query = input("\nEnter your question (or type 'exit'): ")
        if query.lower() in ["exit", "quit"]:
            break
        if not query.strip():
            print("Please enter a valid question.")
            continue
            
        # Retrieve relevant documents first
        docs = retriever.get_relevant_documents(query)
        if not docs:
            print("No relevant documents found. Try rephrasing your question.")
            continue
            
        # Generate answer using retrieved context
        context = "\n\n".join([d.page_content for d in docs])
        answer = qa_chain.invoke({"context": context, "question": query})
        
        print("\nAnswer:", answer)
        print("\nSources:")
        for i, doc in enumerate(docs, 1):
            source = doc.metadata.get('source', 'Unknown')
            print(f"{i}. {Path(source).name} [Page: {doc.metadata.get('page', 'N/A')}]")
    except Exception as e:
        print(f"Error processing query: {e}")

print("Exiting Documentation Q&A. Goodbye!")