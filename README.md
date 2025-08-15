# Branching Tutor AI

A task decomposition and learning assistant that helps users break down complex goals into manageable subtasks with independent contexts and easy navigation.

## Project Structure

```
```
branching-tutor-ai/
├── frontend/                 # Next.js React application
├── backend/                  # FastAPI Python backend with database
├── docker-compose.yml        # Local development services
└── README.md
```
```

## Quick Start

1. **Database Setup**:
   ```bash
   cd database
   docker-compose up -d
   npm run migrate
   ```

2. **Backend**:
   ```bash
   cd backend
   pip install -r requirements.txt
   python -m uvicorn main:app --reload
   ```

3. **Frontend**:
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

## Tech Stack

- **Frontend**: Next.js 14, React 18, TypeScript, Tailwind CSS, Zustand
- **Backend**: Python FastAPI, RESTful APIs, Pydantic, SQLAlchemy
- **Database**: PostgreSQL 15 with pgvector extension
- **Search**: Elasticsearch/OpenSearch integration
- **AI/LLM**: OpenAI GPT-4, Claude (configurable)
- **Development**: Docker, ESLint, Prettier, Black, isort

## Features

- Task decomposition into hierarchical task graphs
- Independent context per subtask (Facts, Materials, Checkpoints)
- Keyframe summaries and timeline navigation
- Anti-hallucination guardrails
- RAG-enhanced knowledge retrieval
- Cross-task search and bookmarking
