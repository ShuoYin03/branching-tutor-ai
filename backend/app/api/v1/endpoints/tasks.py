from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.auth import get_current_user
from app.models.schemas import (
    TaskCreate, TaskResponse, TaskUpdate, TaskNodeResponse, 
    ContextPackResponse, TaskStatus
)
from app.models.database import Task, TaskNode, ContextPack
from app.services.llm_service import LLMService

router = APIRouter()
llm_service = LLMService()

@router.post("/", response_model=TaskResponse)
async def create_task(
    task_data: TaskCreate,
    current_user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new task with AI decomposition"""
    # Use LLM to decompose the task
    decomposition = await llm_service.decompose_task(task_data)
    
    # Create the main task
    db_task = Task(
        user_id=current_user_id,
        title=task_data.title,
        description=task_data.description,
        status=TaskStatus.DRAFT
    )
    
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    
    # TODO: Create task nodes and context packs from decomposition
    # This would involve parsing the LLM response and creating the task tree
    
    return db_task

@router.get("/", response_model=List[TaskResponse])
async def get_user_tasks(
    current_user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all tasks for the current user"""
    tasks = db.query(Task).filter(Task.user_id == current_user_id).all()
    return tasks

@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(
    task_id: str,
    current_user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific task"""
    task = db.query(Task).filter(
        Task.id == task_id,
        Task.user_id == current_user_id
    ).first()
    
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    
    return task

@router.put("/{task_id}", response_model=TaskResponse)
async def update_task(
    task_id: str,
    task_update: TaskUpdate,
    current_user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update a task"""
    task = db.query(Task).filter(
        Task.id == task_id,
        Task.user_id == current_user_id
    ).first()
    
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    
    # Update fields
    update_data = task_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(task, field, value)
    
    db.commit()
    db.refresh(task)
    
    return task

@router.delete("/{task_id}")
async def delete_task(
    task_id: str,
    current_user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a task"""
    task = db.query(Task).filter(
        Task.id == task_id,
        Task.user_id == current_user_id
    ).first()
    
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    
    db.delete(task)
    db.commit()
    
    return {"message": "Task deleted successfully"}

@router.get("/{task_id}/nodes", response_model=List[TaskNodeResponse])
async def get_task_nodes(
    task_id: str,
    current_user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all nodes for a task"""
    # Verify task ownership
    task = db.query(Task).filter(
        Task.id == task_id,
        Task.user_id == current_user_id
    ).first()
    
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    
    nodes = db.query(TaskNode).filter(TaskNode.task_id == task_id).all()
    return nodes
