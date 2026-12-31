# DocuMind AI

**AI-Powered Document Assistant using Hybrid Retrieval-Augmented Generation (RAG)**

DocuMind AI allows users to upload PDF documents and ask questions using intelligent document retrieval and AI-generated answers.

## Key Features

- PDF upload and text extraction
- Semantic search using Sentence Transformers
- Keyword search using BM25
- Hybrid retrieval using Reciprocal Rank Fusion (RRF)
- Cross-Encoder reranking
- Gemini-powered question answering
- Document Only and Document + AI Insights modes
- User registration and login with JWT authentication
- Interactive Streamlit dashboard
- FastAPI backend
- ChromaDB vector storage

## Technology Stack

- Python
- FastAPI
- Streamlit
- ChromaDB
- Sentence Transformers
- BM25
- Cross-Encoder
- Google Gemini
- JWT Authentication

## How It Works

1. Upload a PDF document.
2. Extract and split its text into chunks.
3. Generate embeddings and store them in ChromaDB.
4. Retrieve relevant content using semantic and keyword search.
5. Combine results using Reciprocal Rank Fusion.
6. Rerank results using a Cross-Encoder.
7. Generate answers using Gemini.

## Run Locally

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure `.env`:

```env
GEMINI_API_KEY=your_gemini_api_key
JWT_SECRET_KEY=your_secret_key
```

Start the backend:

```bash
python -m uvicorn app.main:app --reload --reload-dir app
```

Start the frontend in another terminal:

```bash
streamlit run frontend.py
```


## Run DocuMind AI Locally

### Prerequisites
- Python 3.14+
- Ubuntu / WSL
- Project virtual environment (`.venv`)
- `.env` file with the required API keys and configuration

### 1. Navigate to the project directory

```bash
cd /mnt/e/AI-Projects/KnowledgeHub-AI
```

### 2. Activate the virtual environment

```bash
source .venv/bin/activate
```

### 3. Start DocuMind AI

```bash
./run.sh
```

The launcher automatically:
- Checks whether the FastAPI backend is running.
- Starts the backend if it is not running.
- Checks whether the Streamlit frontend is running.
- Starts the frontend if it is not running.
- Avoids starting duplicate services.
- Reports startup errors and provides log locations.

### 4. Access the application

| Service | URL |
|---|---|
| DocuMind AI Frontend | http://localhost:8501 |
| FastAPI Backend | http://127.0.0.1:8000 |
| API Documentation | http://127.0.0.1:8000/docs |
| Backend Health | http://127.0.0.1:8000/health |

### 5. View application logs

Backend logs:

```bash
tail -f /tmp/documind-ai-logs/backend.log
```

Frontend logs:

```bash
tail -f /tmp/documind-ai-logs/frontend.log
```

### 6. Manual startup (alternative)

If you prefer starting services manually:

**Terminal 1 — Backend**

```bash
cd /mnt/e/AI-Projects/KnowledgeHub-AI
source .venv/bin/activate
python -m uvicorn app.main:app --reload --reload-dir app
```

**Terminal 2 — Frontend**

```bash
cd /mnt/e/AI-Projects/KnowledgeHub-AI
source .venv/bin/activate
streamlit run frontend.py
```

**Recommended:** Use `./run.sh` for normal startup.


Open:
- Frontend: http://localhost:8501
- API: http://127.0.0.1:8000
- Swagger Docs: http://127.0.0.1:8000/docs

## Answer Modes

**Document Only:** Answers strictly based on uploaded document content.

**Document + AI Insights:** Provides document-based answers with additional AI-generated insights.

## Project Objective

To demonstrate practical implementation of Hybrid RAG, intelligent information retrieval, document processing, and LLM integration.

## Author

**Pragat Shukla**

GitHub: https://github.com/Pragat2021

**Status:** Active Development


<img width="1803" height="980" alt="image" src="https://github.com/user-attachments/assets/bdfa4b74-82c3-44df-8e50-732f817920be" />

<img width="1798" height="976" alt="image" src="https://github.com/user-attachments/assets/a35c9492-dac1-4579-a362-87e8391e563a" />
