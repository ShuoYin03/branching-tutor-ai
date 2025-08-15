from sqlalchemy import Column, String, Integer, Boolean, Text, DateTime, Float, ForeignKey, JSON, ARRAY
from sqlalchemy.dialects.postgresql import UUID, ENUM
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid

from app.core.database import Base

# Enums
task_status_enum = ENUM(
    'draft', 'in_progress', 'completed', 'cancelled',
    name='task_status',
    create_type=False
)

node_status_enum = ENUM(
    'not_started', 'in_progress', 'completed', 'blocked', 'skipped',
    name='node_status',
    create_type=False
)

material_status_enum = ENUM(
    'needed', 'available', 'in_use', 'consumed', 'missing',
    name='material_status',
    create_type=False
)

constraint_type_enum = ENUM(
    'time', 'budget', 'allergy', 'preference', 'skill_level', 'equipment',
    name='constraint_type',
    create_type=False
)

source_type_enum = ENUM(
    'knowledge_base', 'user_upload', 'web_scrape', 'conversation',
    name='source_type',
    create_type=False
)

class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False, index=True)
    name = Column(String(255), nullable=False)
    hashed_password = Column(String(255), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    tasks = relationship("Task", back_populates="user")
    bookmarks = relationship("Bookmark", back_populates="user")
    user_resources = relationship("UserResource", back_populates="user")

class Task(Base):
    __tablename__ = "tasks"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(500), nullable=False)
    description = Column(Text)
    status = Column(task_status_enum, default='draft')
    root_node_id = Column(UUID(as_uuid=True), ForeignKey("task_nodes.id", ondelete="SET NULL"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    user = relationship("User", back_populates="tasks")
    nodes = relationship("TaskNode", back_populates="task", foreign_keys="TaskNode.task_id")
    root_node = relationship("TaskNode", foreign_keys=[root_node_id], post_update=True)

class TaskNode(Base):
    __tablename__ = "task_nodes"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    task_id = Column(UUID(as_uuid=True), ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False)
    parent_id = Column(UUID(as_uuid=True), ForeignKey("task_nodes.id", ondelete="SET NULL"))
    title = Column(String(500), nullable=False)
    description = Column(Text)
    status = Column(node_status_enum, default='not_started')
    estimated_duration = Column(Integer)  # minutes
    actual_duration = Column(Integer)
    position_x = Column(Float, default=0)
    position_y = Column(Float, default=0)
    position_level = Column(Integer, default=0)
    latest_summary = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    task = relationship("Task", back_populates="nodes", foreign_keys=[task_id])
    parent = relationship("TaskNode", remote_side=[id])
    children = relationship("TaskNode")
    context_pack = relationship("ContextPack", back_populates="node", uselist=False)
    conversations = relationship("ConversationTurn", back_populates="node")
    snapshots = relationship("Snapshot", back_populates="node")

class NodeDependency(Base):
    __tablename__ = "node_dependencies"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    from_node_id = Column(UUID(as_uuid=True), ForeignKey("task_nodes.id", ondelete="CASCADE"), nullable=False)
    to_node_id = Column(UUID(as_uuid=True), ForeignKey("task_nodes.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class ContextPack(Base):
    __tablename__ = "context_packs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    node_id = Column(UUID(as_uuid=True), ForeignKey("task_nodes.id", ondelete="CASCADE"), nullable=False, unique=True)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    node = relationship("TaskNode", back_populates="context_pack")
    facts = relationship("Fact", back_populates="context_pack")
    materials = relationship("Material", back_populates="context_pack")
    checkpoints = relationship("Checkpoint", back_populates="context_pack")
    decisions = relationship("Decision", back_populates="context_pack")
    constraints = relationship("Constraint", back_populates="context_pack")

class Fact(Base):
    __tablename__ = "facts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    context_pack_id = Column(UUID(as_uuid=True), ForeignKey("context_packs.id", ondelete="CASCADE"), nullable=False)
    content = Column(Text, nullable=False)
    source = Column(String(500))
    confidence = Column(Float, default=1.0)
    verified = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    context_pack = relationship("ContextPack", back_populates="facts")

class Material(Base):
    __tablename__ = "materials"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    context_pack_id = Column(UUID(as_uuid=True), ForeignKey("context_packs.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(255), nullable=False)
    quantity = Column(Float)
    unit = Column(String(50))
    status = Column(material_status_enum, default='needed')
    notes = Column(Text)
    required = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    context_pack = relationship("ContextPack", back_populates="materials")

class Checkpoint(Base):
    __tablename__ = "checkpoints"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    context_pack_id = Column(UUID(as_uuid=True), ForeignKey("context_packs.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(500), nullable=False)
    description = Column(Text)
    completed = Column(Boolean, default=False)
    completed_at = Column(DateTime(timezone=True))
    verification_method = Column(Text)
    order_index = Column(Integer, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    context_pack = relationship("ContextPack", back_populates="checkpoints")

class Decision(Base):
    __tablename__ = "decisions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    context_pack_id = Column(UUID(as_uuid=True), ForeignKey("context_packs.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(500), nullable=False)
    description = Column(Text, nullable=False)
    alternatives = Column(JSON)
    rationale = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    context_pack = relationship("ContextPack", back_populates="decisions")

class Constraint(Base):
    __tablename__ = "constraints"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    context_pack_id = Column(UUID(as_uuid=True), ForeignKey("context_packs.id", ondelete="CASCADE"), nullable=False)
    type = Column(constraint_type_enum, nullable=False)
    description = Column(Text, nullable=False)
    value = Column(Text)
    priority = Column(Integer, default=1)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    context_pack = relationship("ContextPack", back_populates="constraints")

class ConversationTurn(Base):
    __tablename__ = "conversation_turns"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    node_id = Column(UUID(as_uuid=True), ForeignKey("task_nodes.id", ondelete="CASCADE"), nullable=False)
    user_message = Column(Text, nullable=False)
    assistant_response = Column(Text, nullable=False)
    context_used = Column(JSON)
    model_provider = Column(String(100))
    model_name = Column(String(100))
    temperature = Column(Float)
    max_tokens = Column(Integer)
    prompt_tokens = Column(Integer)
    completion_tokens = Column(Integer)
    is_keyframe = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    node = relationship("TaskNode", back_populates="conversations")
    citations = relationship("Citation", back_populates="conversation_turn")

class Citation(Base):
    __tablename__ = "citations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    conversation_turn_id = Column(UUID(as_uuid=True), ForeignKey("conversation_turns.id", ondelete="CASCADE"), nullable=False)
    source_type = Column(source_type_enum, nullable=False)
    source_id = Column(String(255))
    content = Column(Text, nullable=False)
    relevance_score = Column(Float, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    conversation_turn = relationship("ConversationTurn", back_populates="citations")

class Snapshot(Base):
    __tablename__ = "snapshots"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    node_id = Column(UUID(as_uuid=True), ForeignKey("task_nodes.id", ondelete="CASCADE"), nullable=False)
    conversation_turn_id = Column(UUID(as_uuid=True), ForeignKey("conversation_turns.id", ondelete="SET NULL"))
    summary = Column(Text, nullable=False)
    key_points = Column(JSON)
    decisions = Column(JSON)
    next_steps = Column(JSON)
    risks = Column(JSON)
    state = Column(JSON)
    version = Column(Integer, default=1)
    # embedding = Column(Vector(1536))  # Will need pgvector extension
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    node = relationship("TaskNode", back_populates="snapshots")

class KnowledgeBase(Base):
    __tablename__ = "knowledge_base"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(500), nullable=False)
    content = Column(Text, nullable=False)
    content_type = Column(String(100))
    metadata = Column(JSON)
    # embedding = Column(Vector(1536))  # Will need pgvector extension
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

class UserResource(Base):
    __tablename__ = "user_resources"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    task_id = Column(UUID(as_uuid=True), ForeignKey("tasks.id", ondelete="CASCADE"))
    title = Column(String(500), nullable=False)
    content = Column(Text, nullable=False)
    source_url = Column(String(1000))
    file_path = Column(String(1000))
    content_type = Column(String(100))
    # embedding = Column(Vector(1536))  # Will need pgvector extension
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    user = relationship("User", back_populates="user_resources")

class Bookmark(Base):
    __tablename__ = "bookmarks"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    conversation_turn_id = Column(UUID(as_uuid=True), ForeignKey("conversation_turns.id", ondelete="CASCADE"))
    snapshot_id = Column(UUID(as_uuid=True), ForeignKey("snapshots.id", ondelete="CASCADE"))
    title = Column(String(500))
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    user = relationship("User", back_populates="bookmarks")
