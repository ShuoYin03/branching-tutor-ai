from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum

# Enums
class TaskStatus(str, Enum):
    DRAFT = "draft"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class NodeStatus(str, Enum):
    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    BLOCKED = "blocked"
    SKIPPED = "skipped"

class MaterialStatus(str, Enum):
    NEEDED = "needed"
    AVAILABLE = "available"
    IN_USE = "in_use"
    CONSUMED = "consumed"
    MISSING = "missing"

class ConstraintType(str, Enum):
    TIME = "time"
    BUDGET = "budget"
    ALLERGY = "allergy"
    PREFERENCE = "preference"
    SKILL_LEVEL = "skill_level"
    EQUIPMENT = "equipment"

class SourceType(str, Enum):
    KNOWLEDGE_BASE = "knowledge_base"
    USER_UPLOAD = "user_upload"
    WEB_SCRAPE = "web_scrape"
    CONVERSATION = "conversation"

# Base models
class BaseSchema(BaseModel):
    class Config:
        from_attributes = True

# User models
class UserBase(BaseSchema):
    email: str
    name: str

class UserCreate(UserBase):
    password: str

class UserResponse(UserBase):
    id: str
    created_at: datetime
    updated_at: datetime

# Task models
class TaskBase(BaseSchema):
    title: str
    description: Optional[str] = None

class TaskCreate(TaskBase):
    goal: str
    constraints: Optional[List[Dict[str, Any]]] = []

class TaskUpdate(BaseSchema):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[TaskStatus] = None

class TaskResponse(TaskBase):
    id: str
    status: TaskStatus
    root_node_id: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    user_id: str

# Node models
class NodePosition(BaseSchema):
    x: float
    y: float
    level: int

class TaskNodeBase(BaseSchema):
    title: str
    description: Optional[str] = None
    estimated_duration: Optional[int] = None
    position: NodePosition

class TaskNodeCreate(TaskNodeBase):
    task_id: str
    parent_id: Optional[str] = None
    dependencies: List[str] = []

class TaskNodeUpdate(BaseSchema):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[NodeStatus] = None
    position: Optional[NodePosition] = None
    actual_duration: Optional[int] = None

class TaskNodeResponse(TaskNodeBase):
    id: str
    task_id: str
    parent_id: Optional[str] = None
    status: NodeStatus
    dependencies: List[str] = []
    latest_summary: Optional[str] = None
    actual_duration: Optional[int] = None
    created_at: datetime
    updated_at: datetime

# Context Pack models
class FactBase(BaseSchema):
    content: str
    source: Optional[str] = None
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)
    verified: bool = False

class FactCreate(FactBase):
    pass

class FactResponse(FactBase):
    id: str
    created_at: datetime

class MaterialBase(BaseSchema):
    name: str
    quantity: Optional[float] = None
    unit: Optional[str] = None
    notes: Optional[str] = None
    required: bool = True

class MaterialCreate(MaterialBase):
    pass

class MaterialUpdate(BaseSchema):
    status: Optional[MaterialStatus] = None
    notes: Optional[str] = None

class MaterialResponse(MaterialBase):
    id: str
    status: MaterialStatus
    created_at: datetime
    updated_at: datetime

class CheckpointBase(BaseSchema):
    title: str
    description: Optional[str] = None
    verification_method: Optional[str] = None
    order_index: int

class CheckpointUpdate(BaseSchema):
    completed: bool
    verification_method: Optional[str] = None

class CheckpointResponse(CheckpointBase):
    id: str
    completed: bool
    completed_at: Optional[datetime] = None
    created_at: datetime

class DecisionBase(BaseSchema):
    title: str
    description: str
    alternatives: Optional[List[str]] = []
    rationale: Optional[str] = None

class DecisionResponse(DecisionBase):
    id: str
    created_at: datetime

class ConstraintBase(BaseSchema):
    type: ConstraintType
    description: str
    value: Optional[str] = None
    priority: int = 1

class ConstraintResponse(ConstraintBase):
    id: str
    created_at: datetime

class ContextPackResponse(BaseSchema):
    id: str
    node_id: str
    facts: List[FactResponse] = []
    materials: List[MaterialResponse] = []
    checkpoints: List[CheckpointResponse] = []
    decisions: List[DecisionResponse] = []
    constraints: List[ConstraintResponse] = []
    updated_at: datetime

# Conversation models
class ChatRequest(BaseSchema):
    message: str
    context_flags: List[str] = []
    include_history: bool = True

class ModelInfo(BaseSchema):
    provider: str
    model: str
    temperature: float
    max_tokens: int
    prompt_tokens: int
    completion_tokens: int

class CitationResponse(BaseSchema):
    id: str
    source_type: SourceType
    source_id: Optional[str] = None
    content: str
    relevance_score: float
    created_at: datetime

class ConversationTurnResponse(BaseSchema):
    id: str
    node_id: str
    user_message: str
    assistant_response: str
    context_used: List[str] = []
    citations: List[CitationResponse] = []
    model_info: ModelInfo
    is_keyframe: bool
    created_at: datetime

class ChatResponse(BaseSchema):
    conversation_turn: ConversationTurnResponse
    keyframe: Optional[Dict[str, Any]] = None
    external_inferences: List[str] = []

# Snapshot models
class SnapshotResponse(BaseSchema):
    id: str
    node_id: str
    summary: str
    key_points: List[str] = []
    decisions: List[str] = []
    next_steps: List[str] = []
    risks: List[str] = []
    state: Dict[str, Any] = {}
    version: int
    created_at: datetime

# Search models
class SearchRequest(BaseSchema):
    query: str
    scope: str = "all"
    task_id: Optional[str] = None
    node_id: Optional[str] = None
    content_types: Optional[List[str]] = None
    limit: int = Field(default=20, le=100)

class SearchContext(BaseSchema):
    task_title: str
    node_title: str
    path: List[str] = []

class SearchResult(BaseSchema):
    id: str
    type: str
    title: str
    content: str
    context: SearchContext
    relevance_score: float
    created_at: datetime

# Bookmark models
class BookmarkCreate(BaseSchema):
    conversation_turn_id: Optional[str] = None
    snapshot_id: Optional[str] = None
    title: Optional[str] = None
    notes: Optional[str] = None

class BookmarkResponse(BaseSchema):
    id: str
    user_id: str
    conversation_turn_id: Optional[str] = None
    snapshot_id: Optional[str] = None
    title: Optional[str] = None
    notes: Optional[str] = None
    created_at: datetime
