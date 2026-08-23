# DocuMind AI — RAG Document Intelligence Assistant

An LLM-powered assistant that answers questions by retrieving from uploaded
documents (RAG) or by calling external tools through the Model Context
Protocol (MCP), orchestrated with a LangGraph agent workflow.

## Features

- Document ingestion: PDF/TXT/MD → clean → chunk → embed → store in ChromaDB
- Semantic retrieval with source citations
- LangGraph agent that routes each question to:
  - **RAG** — answer grounded in indexed documents
  - **Tool (MCP)** — look up a support ticket via an MCP tool server
  - **Direct** — general conversation, no lookup needed
- Example MCP server (`ticket_server.py`) exposing a `lookup_ticket` tool over stdio
- Dockerized deployment

## Architecture

```
User
  |
FastAPI (/api/v1/chat, /api/v1/documents/upload)
  |
LangGraph Agent
  |
route_node --decides--> rag_node | tool_node | direct_node
                           |         |
                      ChromaDB   MCP Client -> ticket_server.py (MCP tool)
                      (vector       |
                       search)   External system (mocked)
                           |         |
                            \       /
                             LLM (ChatOpenAI)
                                |
                             answer
```

## Project Structure

```
documind-ai/
├── app/
│   ├── main.py
│   ├── config.py
│   ├── schemas.py
│   ├── ingestion/
│   │   ├── loader.py       # PDF/text extraction
│   │   ├── chunker.py      # recursive text splitting
│   │   └── embedder.py     # OpenAI embeddings wrapper
│   ├── rag/
│   │   ├── vector_store.py # ChromaDB add/query
│   │   ├── retriever.py    # formats retrieval for the agent
│   │   └── prompts.py      # prompt templates
│   ├── agent/
│   │   ├── state.py        # LangGraph AgentState
│   │   ├── nodes.py        # route / rag / tool / direct nodes
│   │   └── graph.py        # graph wiring
│   ├── mcp_tools/
│   │   ├── ticket_server.py  # example MCP tool server
│   │   └── mcp_client.py     # MCP client used by tool_node
│   └── routers/
│       ├── documents.py
│       └── chat.py
├── data/
│   ├── chroma/              # persisted vector store (created at runtime)
│   └── documents/
├── requirements.txt
├── .env.example
├── Dockerfile
└── docker-compose.yml
```

## Local Setup

1. **Create a virtual environment and install dependencies**
   ```bash
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Configure environment variables**
   ```bash
   cp .env.example .env
   # set OPENAI_API_KEY in .env
   ```

3. **Run the API**
   ```bash
   uvicorn app.main:app --reload --port 8001
   ```
   Swagger UI: http://localhost:8001/docs

4. **Ingest a document**
   ```bash
   curl -X POST http://localhost:8001/api/v1/documents/upload \
     -F "file=@/path/to/handbook.pdf"
   ```

5. **Chat with the assistant**
   ```bash
   curl -X POST http://localhost:8001/api/v1/chat \
     -H "Content-Type: application/json" \
     -d '{"session_id": "demo-1", "message": "What is the leave policy?"}'
   ```
   Try a ticket lookup to see the MCP tool route:
   ```bash
   curl -X POST http://localhost:8001/api/v1/chat \
     -H "Content-Type: application/json" \
     -d '{"session_id": "demo-1", "message": "What is the status of ticket T-1001?"}'
   ```

## Run with Docker

```bash
cp .env.example .env
docker compose up --build
```

## Notes

- `ticket_server.py` uses an in-memory mock dataset so the project runs without real ticketing-system credentials — swap in real API calls for production use.
- The vector store persists to `data/chroma` (or a Docker volume) so re-uploading isn't required between restarts.
- For multi-turn memory, extend `AgentState` and `chat.py` to load/save prior turns per `session_id` (e.g., in Redis or Postgres).
