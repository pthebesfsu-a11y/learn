# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

LearnMore is an AI-powered learning platform that transforms static textbooks (PDFs) into interactive, "playable" explanations. It uses a multi-agent pipeline with LangChain and GPT-4o to analyze content, generate interactive simulations, and provide AI tutoring.

**Tech Stack:**
- Frontend: Next.js 16, React 19, Tailwind CSS 4, Framer Motion
- Backend: FastAPI, Python 3.14, LangChain, OpenAI GPT-4o
- Storage: Local file-based (no database)

## Development Commands

### Backend Setup and Running
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
# Set OPENAI_API_KEY in .env (use .env.template as reference)
python main.py  # Runs on http://0.0.0.0:8000 with hot reload
```

### Frontend Setup and Running
```bash
cd frontend
npm install
npm run dev     # Development server on http://localhost:3000
npm run build   # Production build
npm run start   # Production server
npm run lint    # ESLint checking
```

## Architecture Overview

### System Architecture Diagram

```mermaid
graph TB
    subgraph "Frontend (Next.js - Port 3000)"
        UI[User Interface]
        Sidebar[ChapterSidebar.tsx]
        Workspace[Workspace.tsx<br/>Sandboxed iframes]
        Chat[ChatInterface.tsx]
    end

    subgraph "Backend (FastAPI - Port 8000)"
        API[FastAPI Server<br/>main.py]

        subgraph "Services"
            RAG[RAG Service<br/>services/rag.py<br/>BM25 Search]
            Storage[Storage Service<br/>services/storage.py<br/>File-based]
        end

        subgraph "Multi-Agent Pipeline"
            AgentB[Architect Agent<br/>agents/architect.py<br/>Analyzes Content]
            AgentC[Engineer Agent<br/>agents/engineer.py<br/>Generates HTML]
            AgentD[Host Agent<br/>agents/host.py<br/>ReAct Chatbot]
        end
    end

    subgraph "Storage Layer"
        PDFs[(data/<br/>PDF Files)]
        Artifacts[(data/artifacts/<br/>HTML Files)]
        Index[(data/components.json<br/>Metadata Index)]
        Cache[(data/textbook_cache/<br/>Processed Chunks)]
    end

    subgraph "External Services"
        OpenAI[OpenAI GPT-4o API]
    end

    UI --> Sidebar
    UI --> Workspace
    UI --> Chat

    Sidebar -->|POST /upload| API
    Sidebar -->|GET /chapters| API
    Workspace -->|GET /artifact/:id| API
    Chat -->|POST /chat| API

    API --> RAG
    API --> Storage
    API --> AgentB
    API --> AgentC
    API --> AgentD

    RAG --> PDFs
    RAG --> Cache
    Storage --> Artifacts
    Storage --> Index

    AgentB -->|LangChain| OpenAI
    AgentC -->|LangChain| OpenAI
    AgentD -->|LangChain + Tools| OpenAI
    AgentD -.->|SearchTextbook| RAG
    AgentD -.->|GetWidgets| Storage

    style OpenAI fill:#10a37f
    style UI fill:#0ea5e9
    style API fill:#f59e0b
    style AgentB fill:#8b5cf6
    style AgentC fill:#8b5cf6
    style AgentD fill:#8b5cf6
```

### PDF Processing Pipeline (Sequence Diagram)

```mermaid
sequenceDiagram
    actor User
    participant Sidebar as ChapterSidebar
    participant API as FastAPI
    participant RAG as RAG Service
    participant B as Architect Agent
    participant C as Engineer Agent
    participant Storage as Storage Service
    participant FS as File System
    participant GPT as OpenAI GPT-4o

    User->>Sidebar: Upload PDF
    Sidebar->>API: POST /upload
    API->>FS: Save PDF to data/
    API-->>Sidebar: 202 Processing Started

    Note over API,FS: Background Processing Begins

    API->>RAG: process_pdf(file_path)
    RAG->>FS: Load PDF via PyPDFLoader
    RAG->>RAG: Split into 2000-char chunks<br/>with 200 overlap
    RAG->>RAG: Detect chapters via regex<br/>(Chapter/Unit/Section X)
    RAG->>RAG: Build BM25 index
    RAG->>FS: Cache chunks to memory
    RAG-->>API: Return chapters list

    Note over API: Process first 3 chapters only

    loop For each chapter (max 3)
        API->>RAG: get_chapter_content(chapter_id)
        RAG-->>API: Chapter text (limit 15,000 chars)

        API->>B: analyze_chapter(content)
        B->>GPT: Prompt: Analyze for interactive<br/>opportunities (simulations, viz, games)
        GPT-->>B: List of UISpec objects<br/>(1-3 per chapter)
        B-->>API: UISpec[] with structured output

        loop For each UISpec
            API->>C: generate_component(spec, context)
            C->>GPT: Prompt: Generate self-contained<br/>HTML5 + Tailwind + Vanilla JS
            GPT-->>C: HTML code (may have markdown)
            C->>C: Strip markdown blocks
            C-->>API: Clean HTML string

            API->>Storage: save_artifact(chapter_id, title,<br/>content, description, type)
            Storage->>Storage: Generate UUID
            Storage->>FS: Write {uuid}.html to data/artifacts/
            Storage->>FS: Update data/components.json index
            Storage-->>API: artifact_id
        end
    end

    Note over API: Processing Complete

    User->>Sidebar: Refresh / Check chapters
    Sidebar->>API: GET /chapters
    API->>RAG: get_chapters()
    RAG-->>API: Chapter IDs
    API-->>Sidebar: Chapter list
    Sidebar->>User: Display chapters
```

### Chat/Query Flow (Sequence Diagram)

```mermaid
sequenceDiagram
    actor User
    participant Chat as ChatInterface
    participant API as FastAPI
    participant D as Host Agent (ReAct)
    participant RAG as RAG Service
    participant Storage as Storage Service
    participant GPT as OpenAI GPT-4o

    User->>Chat: Ask question
    Chat->>API: POST /chat<br/>(input_text, chapter_id)
    API->>D: chat(user_input, chapter_id)

    Note over D,GPT: ReAct Loop Begins

    D->>GPT: Prompt with ReAct template<br/>Question: {user_input}
    GPT-->>D: Thought + Action decision

    alt Action: SearchTextbook
        D->>RAG: query(text, chapter_id)
        RAG->>RAG: Tokenize query
        RAG->>RAG: Filter chunks by chapter
        RAG->>RAG: BM25 scoring
        RAG-->>D: Top 4 relevant chunks
        D->>GPT: Observation: [search results]
        GPT-->>D: Thought + Next action or Final Answer
    else Action: GetInteractiveWidgets
        D->>Storage: get_artifacts(chapter_id)
        Storage->>Storage: Read components.json
        Storage-->>D: List of artifact metadata
        D->>GPT: Observation: [available widgets]
        GPT-->>D: Thought + Next action or Final Answer
    end

    Note over D,GPT: Repeat until Final Answer

    D-->>API: Final Answer text
    API-->>Chat: Response JSON
    Chat->>User: Display answer

    opt User wants to view widget
        User->>Chat: Click widget link
        Chat->>API: GET /artifact/{artifact_id}
        API->>Storage: get_artifact_path(artifact_id)
        Storage-->>API: File path
        API-->>Chat: HTML file
        Chat->>User: Render in sandboxed iframe
    end
```

### Multi-Agent Pipeline

The system uses four agents that work in sequence:

1. **RAG Service** (`services/rag.py`):
   - Processes PDFs using `PyPDFLoader` and `RecursiveCharacterTextSplitter`
   - Detects chapters via regex matching "Chapter X", "Unit X", "Section X" patterns
   - Uses BM25Okapi (pure Python, no C extensions) for semantic search
   - Stores chunks in memory with chapter metadata

2. **Architect Agent (AgentB)** (`agents/architect.py`):
   - Analyzes chapter content (limited to 15,000 chars per chapter for speed)
   - Uses LangChain's `with_structured_output()` to generate `UISpec` objects
   - Identifies 1-3 interactive opportunities per chapter (simulations, visualizations, games)
   - Focuses on "playable explanations" rather than simple quizzes

3. **Engineer Agent (AgentC)** (`agents/engineer.py`):
   - Takes `UISpec` from Architect and generates self-contained HTML5 code
   - Uses Tailwind CSS via CDN, vanilla JavaScript (occasionally Chart.js/Three.js/p5.js)
   - Strips markdown code blocks from LLM responses before saving
   - All output is single-file HTML with inline `<style>` and `<script>` tags

4. **Host Agent (AgentD)** (`agents/host.py`):
   - ReAct agent for student interactions
   - Uses two tools: `SearchTextbook` (RAG query) and `GetInteractiveWidgets` (storage lookup)
   - Responds to student questions and retrieves generated artifacts

### Data Flow

1. **Upload** (`POST /upload`): User uploads PDF → saved to `backend/data/` → processing triggered in background
2. **Processing** (`process_textbook` function in `main.py`):
   - RAG processes PDF and extracts chapters
   - For first 3 chapters (speed optimization):
     - Architect analyzes → produces list of UISpec objects
     - Engineer generates HTML for each spec → saved to `data/artifacts/`
     - Metadata stored in `data/components.json`
3. **Query** (`POST /chat`): User asks question → Host agent searches textbook and retrieves widgets
4. **Render** (`GET /artifact/{artifact_id}`): Frontend fetches HTML artifact and renders in sandboxed iframe

### Storage Service (`services/storage.py`)

- **File Structure:**
  - `data/artifacts/` - Stores generated HTML files as `{uuid}.html`
  - `data/components.json` - Index mapping `chapter_id` → list of artifact metadata
- No database; all persistence via JSON files
- Each artifact has UUID, title, description, type, and filename

### Frontend Structure

- **Components:**
  - `ChapterSidebar.tsx` - Upload button, chapter navigation
  - `Workspace.tsx` - Renders interactive artifacts in sandboxed iframes
  - `ChatInterface.tsx` - Chat UI for Host Agent interactions
- **Page:** `app/page.tsx` - Main layout combining all components
- Uses Framer Motion for animations, Lucide React for icons

## Key Implementation Details

### Chapter Detection Heuristic
In `rag.py`, chapters are detected by regex matching the first 50 characters of each chunk:
```python
if re.match(r"^(Chapter|Unit|Section)\s+\d+", content_start, re.IGNORECASE):
```
This means the system expects standard textbook formatting. Custom parsing may be needed for non-standard PDFs.

### Security: Iframe Sandboxing
All generated HTML artifacts are rendered in sandboxed iframes (in `Workspace.tsx`) to isolate potentially unsafe code from the main application.

### Context Window Limitations
- Architect agent receives max 15,000 chars per chapter (`main.py:70`)
- For large textbooks, only first 3 chapters are processed (`main.py:62`)
- These are prototype speed optimizations and can be adjusted

### Agent Verbosity
Host Agent (AgentD) runs with `verbose=True`, so ReAct reasoning steps are logged to console during `/chat` requests.

## API Endpoints

- `GET /` - Health check
- `POST /upload` - Upload PDF (triggers background processing)
- `GET /chapters` - List all detected chapter IDs
- `GET /chapter/{chapter_id}/artifacts` - Get artifacts for a chapter
- `GET /artifact/{artifact_id}` - Download HTML artifact
- `POST /chat` - Send message to Host Agent (query params: `input_text`, `chapter_id`)

## Environment Variables

Backend requires `OPENAI_API_KEY` in `backend/.env` (see `backend/.env.template`).

## Testing Locally

1. Start backend first (port 8000)
2. Start frontend (port 3000)
3. Navigate to http://localhost:3000
4. Upload a PDF via sidebar
5. Wait for processing (watch backend logs)
6. Select a chapter → see generated artifacts in workspace
7. Use chat interface to ask questions
