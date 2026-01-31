# AGENTS.md - Coding Guidelines for LearnMore

## Build, Lint & Test Commands

### Backend (Python/FastAPI)
```bash
cd backend
source .venv/bin/activate

# Run development server (auto-reload)
python main.py

# Run single test file
python test_chapter_detection.py
python test_semantic_search.py

# Install dependencies
pip install -r requirements.txt
```

### Frontend (Next.js/React)
```bash
cd frontend

# Development server
npm run dev

# Production build
npm run build

# Lint check
npm run lint

# No test runner configured (add if needed)
```

## Code Style Guidelines

### Python (Backend)

**Imports:**
- Group: stdlib → third-party → local modules
- Separate groups with blank line
- Example: `os, typing` → `fastapi, langchain` → `services, agents`

**Formatting:**
- Follow PEP 8 (4 spaces indentation)
- Line length: ~100 chars (be reasonable)
- Use trailing commas in multi-line collections

**Types:**
- Use type hints for function signatures
- Use `typing` imports: `List, Dict, Optional, Any`
- Pydantic models for structured data (see `agents/architect.py`)

**Naming:**
- Classes: `PascalCase` (e.g., `RAGService`, `AgentB`)
- Functions/variables: `snake_case` (e.g., `process_pdf`, `chapter_id`)
- Constants: `UPPER_CASE` (rare in this codebase)
- Private methods: `_leading_underscore` (e.g., `_update_index`)

**Error Handling:**
- Use `try/except` for external calls (APIs, file I/O)
- Log errors with `print()` for debugging
- Return sensible defaults on failure
- FastAPI: raise `HTTPException` for API errors

**Async:**
- Use `async/await` for all I/O operations
- LLM calls, file operations, HTTP requests should be async

### TypeScript/React (Frontend)

**Imports:**
- React hooks first: `useState, useEffect`
- Components/utils next
- Types last
- Use `@/` path alias for project imports

**Formatting:**
- 4 spaces indentation (match Python)
- Single quotes for strings
- Trailing commas in multi-line objects/arrays

**Types:**
- Define interfaces for props (e.g., `ChatInterfaceProps`)
- Use explicit return types sparingly (let TS infer)
- Enable strict mode (configured in tsconfig.json)

**Naming:**
- Components: `PascalCase` (e.g., `ChatInterface`)
- Props/interfaces: `PascalCase` with suffix (e.g., `Artifact`)
- Functions/variables: `camelCase` (e.g., `handleSend`, `selectedChapterId`)
- Hooks return: `[value, setValue]` pattern

**Components:**
- Use `"use client"` directive for client components
- Default export for page components
- Props destructuring in function params
- Prefer functional components with hooks

**Styling:**
- Tailwind CSS exclusively
- Custom classes in `globals.css` (e.g., `.glass`, `.disco-shadow`)
- Use CSS variables for theming
- Responsive prefixes: `sm:, md:, lg:`

**Error Handling:**
- Wrap API calls in `try/catch`
- Log to console for debugging
- Show user-friendly error messages in UI

## Project Structure

```
backend/
  main.py              # FastAPI entry point
  agents/              # AI agents (architect, engineer, host)
  services/            # Business logic (rag, storage)
  data/                # Local file storage
  test_*.py           # Test scripts

frontend/
  app/                 # Next.js app router
    page.tsx          # Main page
    layout.tsx        # Root layout
    globals.css       # Global styles + Tailwind
  components/          # React components
```

## Key Patterns

**Python Agents:** Inherit from base, implement async methods, use LangChain for LLM calls
**React State:** Use `useState` for local state, lift state up when needed
**API Calls:** Always use `encodeURIComponent` for URL params
**CSS:** Glassmorphism with `backdrop-filter`, accent color: `#6366f1`

## Environment Setup

- Backend requires `OPENAI_API_KEY` in `.env`
- Backend runs on port 8000, frontend on 3000
- CORS enabled for local development
