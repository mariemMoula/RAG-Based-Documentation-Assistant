# Guepard RAG Documentation Q&A System

A Retrieval-Augmented Generation (RAG) application that enables intelligent question-answering over Guepard documentation using LangChain, FAISS vector storage, and local LLM inference via Ollama.

## 📖 Overview

This project implements two interfaces for querying Guepard documentation:

1. **Command-Line Interface** (`rag_app.py`) - Interactive terminal-based Q&A
2. **Web Interface** (`rag_app_streamlit.py`) - User-friendly Streamlit web application

The system uses advanced natural language processing to understand questions and retrieve relevant information from Guepard's documentation, providing accurate answers with source citations.

## 🌟 Features

- **Semantic Search**: Uses embeddings to find contextually relevant documentation chunks
- **Source Attribution**: Provides references to source documents for answer verification
- **Local LLM Integration**: Runs entirely offline using Ollama (Llama3 model)
- **Vector Storage**: Persistent FAISS index for fast retrieval
- **Markdown Processing**: Intelligent parsing and chunking of documentation files
- **Dual Interface**: Both CLI and web-based access options
- **Context-Aware Responses**: Enforces answers based strictly on documentation content

## 🏗️ Architecture

### Core Components

1. **Document Loading & Processing**

   - Loads Markdown files from `docs/` directory
   - Cleans and preprocesses content (removes code blocks, images)
   - Splits documents by headers and into manageable chunks

2. **Embedding & Vector Storage**

   - Uses `intfloat/multilingual-e5-large` (CLI) or `BAAI/bge-small-en-v1.5` (Streamlit)
   - Stores embeddings in FAISS vector database
   - Persistent storage in `vector_index/` directory

3. **Retrieval & Generation**
   - Max Marginal Relevance (MMR) search for diverse results
   - Llama3 model via Ollama for answer generation
   - Custom prompt templates to ensure factual responses

## 📋 Prerequisites

- **Python**: 3.8 or higher
- **Ollama**: Must be installed and running
- **Llama3 Model**: Downloaded via Ollama

### Installing Ollama

1. Download from [ollama.ai](https://ollama.ai)
2. Install and start the service:
   ```bash
   ollama serve
   ```
3. Pull the Llama3 model:
   ```bash
   ollama pull llama3
   ```

## 🚀 Installation

1. **Clone the repository**:

   ```bash
   git clone <repository-url>
   cd rag-demo
   ```

2. **Install dependencies**:

   ```bash
   pip install -r requirements.txt
   ```

3. **Verify documentation structure**:
   Ensure your `docs/` folder contains Markdown files:
   ```
   docs/
   ├── what-is-guepard/
   │   └── page.md
   ├── why-guepard/
   │   └── page.md
   ├── how-guepard-works/
   │   └── page.md
   └── ...
   ```

## 💻 Usage

### Command-Line Interface

Run the interactive terminal application:

```bash
python rag_app.py
```

**Example interaction**:

```
Welcome to Enhanced Documentation Q&A!
Type your question or 'exit' to quit.

Enter your question: What is Guepard?

Answer: Guepard is a cutting-edge platform that revolutionizes data management
and development. It enhances business software release cycles, data analysis,
and reporting through self-service data provisioning, versioned databases, and
real-time data access.

Sources:
1. page.md [Page: N/A]
2. page.md [Page: N/A]
```

### Streamlit Web Interface

Launch the web application:

```bash
streamlit run rag_app_streamlit.py
```

The application will open in your default browser at `http://localhost:8501`.

**Features**:

- Clean, intuitive UI
- Real-time answer generation
- Source document display
- Progress indicators

## 📦 Dependencies

| Package               | Version | Purpose                         |
| --------------------- | ------- | ------------------------------- |
| langchain             | 0.3.0   | RAG orchestration framework     |
| faiss-cpu             | 1.8.0   | Vector similarity search        |
| sentence-transformers | 3.0.1   | Embedding model support         |
| unstructured          | 0.15.0  | Document parsing                |
| python-dotenv         | 1.0.1   | Environment variable management |
| ollama                | 0.3.3   | Local LLM integration           |

## ⚙️ Configuration

### Environment Variables

Create a `.env` file (optional):

```env
# Currently no environment variables required
# Add as needed for future configurations
```

### Customization Options

**`rag_app.py` Configuration**:

```python
# Embedding model
model_name="intfloat/multilingual-e5-large"

# Chunk settings
chunk_size=512
chunk_overlap=128

# LLM settings
temperature=0.3  # Lower = more focused
num_ctx=4096     # Context window size

# Retrieval settings
search_type="mmr"
k=6              # Number of chunks to retrieve
score_threshold=0.5
```

**`rag_app_streamlit.py` Configuration**:

```python
# Embedding model
model_name="BAAI/bge-small-en-v1.5"

# Chunk settings
chunk_size=800
chunk_overlap=100

# Retrieval settings
k=6
score_threshold=0.8
```

## 🗂️ Project Structure

```
rag-demo/
├── rag_app.py                    # CLI application
├── rag_app_streamlit.py          # Streamlit web app
├── requirements.txt              # Python dependencies
├── README.md                     # This file
├── .env                          # Environment variables (optional)
├── docs/                         # Documentation source files
│   ├── guepard-journey/
│   ├── how-guepard-works/
│   ├── key-principles/
│   ├── step-by-step-guide/
│   ├── terminology/
│   ├── what-is-guepard/
│   └── why-guepard/
└── vector_index/                 # FAISS vector database
    └── index.faiss
```

## 🔧 How It Works

### 1. Document Ingestion

- Scans `docs/` for all `.md` files
- Cleans content (removes code blocks, images, excess whitespace)
- Splits by Markdown headers to preserve document structure
- Further chunks into smaller segments (512-800 tokens)

### 2. Embedding Generation

- Converts text chunks into dense vector representations
- Uses state-of-the-art sentence transformer models
- Stores embeddings in FAISS index for fast retrieval

### 3. Query Processing

- User submits a natural language question
- Question is embedded using the same model
- FAISS performs similarity search to find relevant chunks
- MMR algorithm ensures diversity in retrieved results

### 4. Answer Generation

- Retrieved chunks provide context to the LLM
- Custom prompt template enforces factual responses
- Llama3 generates an answer based solely on context
- Sources are displayed for verification

## 🎯 Best Practices

### For Accurate Answers

- Ask specific, focused questions
- Use terminology from the documentation
- Be clear about what aspect you're interested in

### For System Performance

- Keep documentation files well-structured with clear headers
- Regularly rebuild vector index if documentation changes
- Adjust `chunk_size` based on your document complexity

### Updating Documentation

When documentation changes:

1. Delete the `vector_index/` folder
2. Run the application again to rebuild the index

```bash
rm -rf vector_index/
python rag_app.py
```

## 🐛 Troubleshooting

### "Error initializing Ollama LLM"

- Ensure Ollama is running: `ollama serve`
- Verify Llama3 is installed: `ollama list`
- Pull if missing: `ollama pull llama3`

### "No Markdown files found"

- Check that `docs/` directory exists
- Verify `.md` files are present
- Ensure file paths are correct

### "Vector store error"

- Delete `vector_index/` and rebuild
- Check file permissions
- Verify sufficient disk space

### Poor Answer Quality

- Increase `k` (number of retrieved chunks)
- Adjust `score_threshold` (lower = more permissive)
- Verify documentation content is comprehensive
- Try reformulating your question





---

**Built with** ❤️ using LangChain, FAISS, and Ollama
