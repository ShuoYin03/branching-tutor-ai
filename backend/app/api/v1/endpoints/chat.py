from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.auth import get_current_user
from app.models.schemas import ChatRequest, ChatResponse
from app.models.database import TaskNode, ConversationTurn, ContextPack
from app.services.llm_service import LLMService

router = APIRouter()
llm_service = LLMService()

@router.post("/{node_id}", response_model=ChatResponse)
async def chat_with_node(
    node_id: str,
    chat_request: ChatRequest,
    current_user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Start a conversation with a specific node"""
    # Verify node exists and user has access
    node = db.query(TaskNode).join(TaskNode.task).filter(
        TaskNode.id == node_id,
        TaskNode.task.has(user_id=current_user_id)
    ).first()
    
    if not node:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Node not found"
        )
    
    # Get context pack
    context_pack = db.query(ContextPack).filter(
        ContextPack.node_id == node_id
    ).first()
    
    if not context_pack:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Context pack not found"
        )
    
    # Convert context pack to dict for LLM
    context_data = {
        "facts": [{"content": f.content, "confidence": f.confidence} for f in context_pack.facts],
        "materials": [{"name": m.name, "status": m.status} for m in context_pack.materials],
        "checkpoints": [{"title": c.title, "completed": c.completed} for c in context_pack.checkpoints],
        "decisions": [{"title": d.title, "description": d.description} for d in context_pack.decisions],
        "constraints": [{"type": c.type, "description": c.description} for c in context_pack.constraints]
    }
    
    # Get LLM response
    llm_response = await llm_service.node_coach(chat_request, context_data)
    
    # Save conversation turn
    conversation_turn = ConversationTurn(
        node_id=node_id,
        user_message=chat_request.message,
        assistant_response=llm_response["content"],
        context_used=chat_request.context_flags,
        model_provider="openai",
        model_name="gpt-4",
        temperature=0.7,
        max_tokens=1000,
        prompt_tokens=llm_response.get("usage", {}).get("prompt_tokens", 0),
        completion_tokens=llm_response.get("usage", {}).get("completion_tokens", 0),
        is_keyframe=False  # TODO: Determine if this should be a keyframe
    )
    
    db.add(conversation_turn)
    db.commit()
    db.refresh(conversation_turn)
    
    # TODO: Fact check and generate keyframes if needed
    
    return ChatResponse(
        conversation_turn=conversation_turn,
        keyframe=None,
        external_inferences=[]
    )
