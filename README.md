# DocuMind AI 🚀
### Intelligent Document Search & Hybrid RAG Question Answering System

A production-oriented AI document intelligence platform combining semantic search, keyword retrieval, reciprocal rank fusion, CrossEncoder reranking and LLM-powered answer generation.

**Built with:** Python · FastAPI · Streamlit · ChromaDB · Sentence Transformers · BM25 · CrossEncoder · Google Gemini

### Key Engineering Highlights

- Hybrid Retrieval Architecture: Semantic Search + BM25 + Reciprocal Rank Fusion.
- CrossEncoder-based document relevance reranking.
- PDF extraction, page-aware chunking and vector indexing.
- Two answer modes: Document-Grounded Answers and AI Insights.
- Persistent vector storage using ChromaDB.
- JWT-based authentication API.
- Automated startup launcher for local development.

### Engineering Case Study

Successfully built and ran the complete application locally. Cloud deployment build completed successfully, but runtime deployment encountered memory constraints on the Render Free instance.

Documented the failure through a technical root-cause analysis covering transformer model loading, PyTorch runtime overhead, embedding generation and CrossEncoder memory requirements.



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

<img width="976" height="873" alt="image" src="https://github.com/user-attachments/assets/2b374c26-fc4b-4ebf-a751-818cafad110a" />

<img width="958" height="885" alt="image" src="https://github.com/user-attachments/assets/bafc7008-5ced-49ee-a68b-78988dec2c67" />

<img width="917" height="833" alt="image" src="https://github.com/user-attachments/assets/33b2498d-cd24-4c71-b2b4-98fd22419864" />




# DocuMind AI — Deployment Failure: Root Cause Analysis

## 1. Deployment Overview

DocuMind AI is a Python-based document intelligence application built using FastAPI, Streamlit, ChromaDB, Sentence Transformers, BM25, Reciprocal Rank Fusion (RRF), CrossEncoder reranking, and Google's Gemini API.

The application worked successfully in the local development environment but encountered deployment failures when deployed to Render's free hosting environment.

The main challenge was not a broken RAG pipeline or an application syntax error. It was the resource consumption of the machine-learning components during deployment and application startup.

## 2. Deployment Environment

| Component | Configuration |
|---|---|
| Hosting platform | Render |
| Backend | FastAPI |
| ASGI server | Uvicorn |
| Frontend | Streamlit |
| Vector database | ChromaDB |
| Embedding model | all-MiniLM-L6-v2 |
| Reranking model | cross-encoder/ms-marco-MiniLM-L-6-v2 |
| Keyword retrieval | BM25 |
| Answer generation | Google Gemini API |
| Deployment memory limit | Approximately 512 MB (Free instance) |

## 3. What Happened During Deployment?

The deployment logs showed the following problems:

- The build process installed large machine-learning dependencies.
- The deployment artifact reached approximately 3.7 GB in compressed/uploaded build output.
- PyTorch, Sentence Transformers, Transformers and related dependencies increased the application's resource requirements.
- Uvicorn attempted to start the FastAPI application.
- The instance exceeded its available memory and restarted.
- Render subsequently reported that it could not detect the application listening on the expected port.

The application therefore failed to remain available after startup.

## 4. Technical Root Cause Analysis

### A. Sentence Transformers — Embedding Model Loading

DocuMind AI uses:

`sentence-transformers/all-MiniLM-L6-v2`

This model converts text into numerical vector embeddings.

The embedding pipeline performs the following operations:

1. Extracts text from uploaded PDF documents.
2. Splits extracted text into smaller chunks.
3. Tokenizes each chunk into model-compatible tokens.
4. Passes tokenized inputs through the transformer model.
5. Generates 384-dimensional vector embeddings.
6. Stores the embeddings in ChromaDB.

The model and its supporting PyTorch and Transformers libraries consume memory.

Importantly, loading the model into application memory creates a baseline memory requirement even before a user performs a search.

### B. CrossEncoder Reranking — Additional Model Memory

DocuMind AI also uses:

`cross-encoder/ms-marco-MiniLM-L-6-v2`

Unlike a bi-encoder embedding model, a CrossEncoder evaluates query-document pairs together to calculate relevance scores.

The retrieval pipeline uses it after initial candidate retrieval.

The current implementation initializes the CrossEncoder at module level:

`reranker = CrossEncoder(MODEL_NAME, device="cpu")`

This means the model is loaded when its Python module is imported.

Consequently, application startup can require memory for both the embedding model and the reranking model.

This is an important contributor to the memory footprint.

### C. PyTorch and Transformer Dependencies

Sentence Transformers and CrossEncoder depend on the PyTorch and Transformers ecosystem.

These dependencies bring additional runtime components, including:

- PyTorch tensor operations.
- Model weights and inference structures.
- Tokenizers.
- Numerical computation libraries.
- Model-loading and caching components.

The deployment build also included large machine-learning dependencies and related NVIDIA/CUDA packages in its logs.

Even when inference is configured for CPU, the dependency environment and loaded models can still require substantial memory.

The overall resource requirement is therefore larger than the size of either model file alone.

### D. Chunking and Tokenization

DocuMind AI currently uses character-based chunking:

- Chunk size: 500 characters.
- Overlap: 100 characters.
- Chunking is performed page by page.

The resulting chunks are tokenized when passed to the Sentence Transformer embedding model.

It is important to distinguish these two operations:

**Chunking** divides extracted document text into manageable sections.

**Tokenization** converts text into token IDs that the transformer model can process.

Neither operation was identified as the primary deployment failure.

However, processing large PDFs can temporarily increase memory usage because text, tokenized batches, and generated embeddings may coexist in memory.

The impact depends on document size and batch processing.

### E. RAG Pipeline Memory Consumption

The hybrid retrieval pipeline contains several stages:

1. Semantic search using Sentence Transformers and ChromaDB.
2. Keyword retrieval using BM25.
3. Reciprocal Rank Fusion to combine retrieval results.
4. Deduplication of candidate documents.
5. CrossEncoder reranking.
6. Gemini API answer generation.

The BM25 implementation retrieves the stored documents and rebuilds its ranking structure during a query.

This can increase temporary memory usage as the document collection grows.

The CrossEncoder also processes query-document pairs during reranking.

However, these retrieval-stage costs are generally incurred when a query is executed, whereas the model-loading cost can occur during application startup.

This distinction matters when diagnosing an instance that restarts before it can serve requests.

## 5. Main Root Cause

**Primary root cause: Insufficient available RAM for the application's machine-learning runtime and model-loading requirements on the Render Free instance.**

The combination of PyTorch, Sentence Transformers, the embedding model, CrossEncoder, ChromaDB and the rest of the FastAPI application created a memory requirement that exceeded the available instance resources.

The application was therefore unable to remain running reliably.

The absence of a detected listening port was a consequence of the application failing to stay alive, rather than proof that the FastAPI port configuration itself was incorrect.

### Root-cause classification

| Area | Finding | Impact |
|---|---|---|
| Instance RAM | Approximately 512 MB available | Critical |
| Embedding model | Transformer model loading | High |
| CrossEncoder | Additional transformer model loading | High |
| PyTorch ecosystem | Runtime and dependency overhead | High |
| Chunking | Character-based processing | Secondary |
| Tokenization | Model input preparation | Secondary |
| BM25 | Rebuilt for each hybrid query | Potential runtime overhead |
| ChromaDB | Persistent vector storage | Additional runtime requirement |
| Port detection | Application restarted before stable availability | Consequence |

## 6. Why Local Development Worked

The local development machine had access to more system memory and local storage resources than the restricted free hosting instance.

The local environment could accommodate:

- Python dependencies.
- PyTorch runtime.
- Sentence Transformer model loading.
- CrossEncoder model loading.
- ChromaDB storage and retrieval.
- FastAPI and Streamlit processes.

The same application could therefore operate locally while exceeding the memory limit of the deployment environment.

This demonstrates the difference between functional correctness and deployment resource compatibility.

## 7. Why We Did Not Remove the RAG Components

A possible workaround would have been to remove CrossEncoder reranking, replace the embedding model, or simplify the hybrid retrieval architecture.

However, these changes would have altered the existing application's retrieval design and potentially affected answer quality.

We decided to preserve the original architecture instead of compromising core functionality merely to fit an undersized hosting environment.

The following capabilities were retained:

- Semantic vector retrieval.
- BM25 keyword retrieval.
- Reciprocal Rank Fusion.
- CrossEncoder reranking.
- Gemini-based answer generation.
- Document-only answer mode.
- Document-based answers with additional AI insights.

## 8. Potential Engineering Improvements

The deployment failure identified several areas for future optimization.

These are potential improvements, not changes already implemented.

1. **Model lifecycle management:** Evaluate controlled or lazy model initialization instead of loading every model during module import.
2. **Memory profiling:** Measure actual RAM consumption during startup, PDF indexing, semantic retrieval and reranking.
3. **Batch processing:** Evaluate embedding batch sizes to reduce peak memory usage.
4. **BM25 optimization:** Evaluate caching or maintaining a reusable keyword index instead of rebuilding it for every query.
5. **Resource monitoring:** Record memory usage and application health during deployment.
6. **Deployment sizing:** Select infrastructure with sufficient memory for both transformer models and the application runtime.
7. **Graceful startup:** Add startup diagnostics to distinguish missing configuration, model download failures and memory-related termination.

Any optimization must preserve the existing hybrid RAG functionality and be validated against the current implementation.

## 9. Final Engineering Takeaway

The deployment failure was an infrastructure-resource compatibility problem rather than evidence that the RAG architecture was fundamentally broken.

The experience highlighted an important lesson:

Building an AI application that works locally is only one part of engineering. Deploying it requires understanding model-loading behavior, runtime memory consumption, dependency footprints, retrieval-stage resource usage and infrastructure limitations.

**The key lesson from DocuMind AI: AI deployment requires resource-aware architecture, not just working application code.**





## 3. Deployment Timeline: Build Success vs Runtime Failure

The deployment process had two distinct stages:

### Stage 1: Build — Successful

<badge color="success">BUILD SUCCESSFUL</badge>

- Render successfully installed the project dependencies.
- Python packages, including FastAPI, PyTorch, Sentence Transformers, ChromaDB and other required libraries, were installed.
- The build process completed and the deployment artifact was generated.
- The build output was approximately 3.7 GB in compressed/uploaded size.

### Stage 2: Application Startup and Runtime — Failed

<badge color="danger">DEPLOYMENT FAILED</badge>

- Render attempted to start the FastAPI application using Uvicorn.
- The application encountered resource constraints during startup.
- The instance exceeded its available memory (approximately 512 MB on the Free instance).
- The process was restarted.
- Render could not detect a stable application listening on the expected port.

### What This Means

The dependency installation and build process were successful. The failure occurred during application startup/runtime, when the application needed to load its machine-learning components and maintain the required services.

**Therefore, this was not a build failure. It was a runtime resource exhaustion problem, with insufficient available RAM being the primary suspected cause.**



<img width="1592" height="908" alt="image" src="https://github.com/user-attachments/assets/9b0bfba2-b147-46ac-ab46-f098ec39819a" />
