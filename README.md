# CodeLens 🔍

CodeLens is an intelligent codebase search and understanding platform. It allows users to ingest public GitHub repositories, perform advanced hybrid (keyword + semantic) search across the code, view syntax-highlighted source code, and ask complex codebase questions with citation-linked explanations using Google's Gemini API.

---

## Features

- **GitHub Repository Ingestion:** Easily clone and index any public GitHub repository directly through the web interface.
- **Tree-sitter Code-Aware Chunking:** Parses code structure (classes, functions, methods) to create logical, context-rich chunks instead of naive line splits.
- **PostgreSQL Full-Text Search:** High-performance keyword and full-text searches.
- **Semantic Search via Chroma:** Leverages vector search and the `all-MiniLM-L6-v2` Sentence Transformer model to perform natural-language semantic searches.
- **Hybrid Search Engine:** Normalizes and blends keyword and semantic search results for optimal retrieval accuracy.
- **Citation-Aware Q&A:** Chat with Gemini about the codebase. Responses are clear, structured in Markdown, and link directly to relevant source code citations.
- **Code Viewer:** Fully syntax-highlighted side-by-side code viewer for exploring files and matching citations.
- **Async Indexing:** Uses Celery and Redis to handle repository cloning, parsing, and vector indexing asynchronously.

---

## Architecture

The project runs completely containerized and consists of the following components:

```mermaid
graph TD
    React[React Frontend: Vite] -->|API Requests| Django[Django REST Backend]
    Django -->|Store Metadata & FTS| Postgres[(PostgreSQL DB)]
    Django -->|Queue Indexing Tasks| Redis[(Redis Broker)]
    Redis -->|Consume Tasks| Celery[Celery Workers]
    Celery -->|Generate Vectors| Chroma[(ChromaDB Client)]
    Celery -->|Write Metadata| Postgres
    Django -->|Generate Q&A| Gemini(Gemini API Client)
```

- **Frontend:** React, Vite, Tailwind CSS, react-syntax-highlighter
- **Backend:** Django, Django REST Framework, Tree-sitter
- **Task Queue:** Celery + Redis
- **Database:** PostgreSQL (with full-text search vectors)
- **Vector Store:** ChromaDB (Persisted)
- **LLM Engine:** Gemini API (`gemini-2.5-flash`)

---

## Requirements

To run this application locally, you only need:

1. **Git**
2. **Docker Desktop**
3. **A Gemini API Key**

*Note: You do NOT need Python, Node.js, npm, PostgreSQL, or Redis installed on your local host machine. Docker Compose manages all services and environments.*

---

## Quick Start

Follow these steps to get CodeLens up and running in minutes:

### 1. Clone the repository
```bash
git clone <repository-url>
cd code-lens
```

### 2. Configure the Environment
Copy the example environment file:
- **Windows (Command Prompt):** `copy .env.example .env`
- **Windows (PowerShell):** `Copy-Item .env.example .env`
- **macOS / Linux:** `cp .env.example .env`

Open the newly created `.env` file and insert your Gemini API Key:
```env
GEMINI_API_KEY=your_actual_gemini_api_key_here
```
*(Get your key for free from [Google AI Studio](https://aistudio.google.com/))*

### 3. Run the application
Run the single command to build and start all services:
```bash
docker compose up --build
```
*(Alternatively on Windows, you can simply double-click or run `run.bat`)*

### 4. Access the web interface
Once the containers are running and healthy, open your browser and navigate to:
👉 **[http://localhost:5173](http://localhost:5173)**

---

## Stopping the Application

To stop all running containers:
```bash
docker compose down
```
*(Alternatively on Windows, you can run `stop.bat`)*

---

## Resetting the Databases

If you want to clear all indexed repositories, search history, and starting databases:
```bash
docker compose down -v
```
> [!WARNING]
> This command will permanently delete the Docker named volumes (`postgres_data` and `chroma_data`), purging all database records and vector embedding datasets.

---

## Troubleshooting

- **Docker Compose fails to build or start:** Make sure Docker Desktop is open and running.
- **Port 5173/8000 is already in use:** Stop any other local development servers running React or Django.
- **Gemini API Error:** Verify that your `GEMINI_API_KEY` is pasted correctly in `.env` without quotes.
- **Repository Indexing takes time:** Highlighting/embedding large repositories requires downloading `all-MiniLM-L6-v2` inside the Celery container on first run. Check backend/celery container logs to follow progress:
  ```bash
  docker compose logs -f celery
  ```
