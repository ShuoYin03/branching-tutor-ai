from fastapi import APIRouter

from app.api.v1.endpoints import auth, tasks, nodes, chat, search, bookmarks

api_router = APIRouter()

# Include all route modules
api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(tasks.router, prefix="/tasks", tags=["Tasks"])
api_router.include_router(nodes.router, prefix="/nodes", tags=["Task Nodes"])
api_router.include_router(chat.router, prefix="/chat", tags=["Chat & Conversation"])
api_router.include_router(search.router, prefix="/search", tags=["Search"])
api_router.include_router(bookmarks.router, prefix="/bookmarks", tags=["Bookmarks"])
