# Branching Tutor AI - Setup Guide

## Prerequisites

- Node.js 18+ and npm/yarn
- Docker and Docker Compose (for database services)
- Git

## Quick Start

### 1. Clone and Setup

```bash
cd /Users/shuo.yin/Personal/BreakingAI/branching-tutor-ai

# Install dependencies for all packages
npm install --workspaces
# OR individually:
# Install dependencies (frontend only now)
cd frontend && npm install && cd ..
```

### 2. Start Services

```bash
# Start database services (PostgreSQL, Redis, Elasticsearch)
docker-compose up -d

# Wait for services to be ready (check with docker-compose logs)
docker-compose logs postgres
```

### 3. Database Setup

```bash
# Navigate to backend directory
cd backend

# Install Python dependencies (including database tools)
pip install -r requirements.txt

# Run database migrations
python database/scripts/migrate.py

# (Optional) Seed with sample data
python database/scripts/seed.py

### 4. Backend Setup

```bash
cd backend

# Copy environment configuration
cp .env.example .env

# Add your OpenAI API key to .env:
# OPENAI_API_KEY=your_key_here

# Install Python dependencies
pip install -r requirements.txt

# Start development server
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 5. Frontend Setup

```bash
cd frontend

# Copy environment configuration
cp .env.example .env.local

# Start development server
npm run dev
```

## Development Workflow

## Project Structure

- `frontend/` - Next.js React application with TypeScript
- `backend/` - FastAPI Python backend with integrated database schemas and migrations

### Key Features Implemented

#### Backend
- ✅ FastAPI RESTful API with OpenAPI documentation
- ✅ Pydantic models for request/response validation
- ✅ SQLAlchemy ORM with PostgreSQL
- ✅ Redis caching service
- ✅ OpenAI LLM integration service
- ✅ Elasticsearch search service
- ✅ JWT authentication with password hashing
- ✅ Async/await support throughout

#### Frontend
- ✅ Next.js 14 with app directory
- ✅ Axios HTTP client for REST API calls
- ✅ SWR for data fetching and caching
- ✅ Zustand state management
- ✅ Tailwind CSS styling
- ✅ Task tree component structure
- ✅ Responsive design system

#### Database
- ✅ Complete schema with pgvector for embeddings
- ✅ Indexes for performance optimization
- ✅ Migration system
- ✅ Row-level security policies

### Next Development Steps

1. **Complete REST API Endpoints**
   - Implement task creation with LLM decomposition
   - Add conversation management endpoints
   - Build search functionality endpoints
   - Add file upload endpoints

2. **Frontend Components**
   - Task creation wizard
   - Chat interface with context chips
   - Keyframe timeline
   - Context panel (facts, materials, checkpoints)

3. **AI Integration**
   - Task decomposer prompts
   - Node coach conversation handling
   - Anti-hallucination fact checking
   - Embedding generation and search

4. **Authentication**
   - User registration/login forms
   - JWT token management
   - Protected routes

## API Endpoints

- **REST API**: http://localhost:8000/api/v1
- **API Documentation**: http://localhost:8000/docs (Swagger UI)
- **Alternative Docs**: http://localhost:8000/redoc (ReDoc)
- **Frontend**: http://localhost:3000

## Database Access

- **PostgreSQL**: localhost:5432
- **Redis**: localhost:6379  
- **Elasticsearch**: localhost:9200

Default credentials in docker-compose.yml

## Environment Variables

### Backend (.env)
```bash
# Database
DB_HOST=localhost
DB_PORT=5432
DB_NAME=branching_tutor_ai
DB_USER=admin
DB_PASSWORD=password

# Services
REDIS_URL=redis://localhost:6379
ELASTICSEARCH_URL=http://localhost:9200

# AI
OPENAI_API_KEY=your_key_here

# Security
JWT_SECRET=your_secret_here

# Server
PORT=8000
NODE_ENV=development
```

### Frontend (.env.local)
```bash
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
NEXT_PUBLIC_APP_URL=http://localhost:3000
```

## Troubleshooting

### Common Issues

1. **Docker services not starting**
   ```bash
   docker-compose down -v
   docker-compose up -d
   ```

2. **Database connection errors**
   - Check if PostgreSQL container is running
   - Verify connection credentials
   - Ensure port 5432 is not in use

3. **TypeScript errors**
   - Build shared types: `cd shared && npm run build`
   - Install missing dependencies
   - Check import paths

4. **GraphQL schema errors**
   - Restart backend server
   - Check for syntax errors in schema.ts
   - Verify all imports are correct

### Development Commands

```bash
# Database (from backend directory)
python database/scripts/migrate.py  # Run migrations
python database/scripts/seed.py     # Seed demo data

# Backend
python -m uvicorn main:app --reload  # Development server
pip install -r requirements.txt      # Install dependencies

# Frontend  
npm run dev        # Development server
npm run build      # Production build
npm run start      # Production server
npm run lint       # Next.js linting
```

## Production Deployment

See deployment guides in `/docs` folder (to be created) for:
- Docker containerization
- Environment configuration
- Database migrations
- SSL setup
- Performance optimization
