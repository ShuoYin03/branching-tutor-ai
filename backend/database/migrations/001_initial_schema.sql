-- Create enum types
CREATE TYPE task_status AS ENUM ('draft', 'in_progress', 'completed', 'cancelled');
CREATE TYPE node_status AS ENUM ('not_started', 'in_progress', 'completed', 'blocked', 'skipped');
CREATE TYPE material_status AS ENUM ('needed', 'available', 'in_use', 'consumed', 'missing');
CREATE TYPE constraint_type AS ENUM ('time', 'budget', 'allergy', 'preference', 'skill_level', 'equipment');
CREATE TYPE source_type AS ENUM ('knowledge_base', 'user_upload', 'web_scrape', 'conversation');

-- Users table (basic authentication)
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Tasks table
CREATE TABLE tasks (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(500) NOT NULL,
    description TEXT,
    status task_status DEFAULT 'draft',
    root_node_id UUID,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Task nodes table
CREATE TABLE task_nodes (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    task_id UUID NOT NULL REFERENCES tasks(id) ON DELETE CASCADE,
    parent_id UUID REFERENCES task_nodes(id) ON DELETE SET NULL,
    title VARCHAR(500) NOT NULL,
    description TEXT,
    status node_status DEFAULT 'not_started',
    estimated_duration INTEGER, -- minutes
    actual_duration INTEGER,
    position_x REAL DEFAULT 0,
    position_y REAL DEFAULT 0,
    position_level INTEGER DEFAULT 0,
    latest_summary TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Node dependencies (many-to-many)
CREATE TABLE node_dependencies (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    from_node_id UUID NOT NULL REFERENCES task_nodes(id) ON DELETE CASCADE,
    to_node_id UUID NOT NULL REFERENCES task_nodes(id) ON DELETE CASCADE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(from_node_id, to_node_id)
);

-- Context packs
CREATE TABLE context_packs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    node_id UUID NOT NULL REFERENCES task_nodes(id) ON DELETE CASCADE,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(node_id)
);

-- Facts
CREATE TABLE facts (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    context_pack_id UUID NOT NULL REFERENCES context_packs(id) ON DELETE CASCADE,
    content TEXT NOT NULL,
    source VARCHAR(500),
    confidence REAL DEFAULT 1.0 CHECK (confidence >= 0 AND confidence <= 1),
    verified BOOLEAN DEFAULT false,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Materials
CREATE TABLE materials (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    context_pack_id UUID NOT NULL REFERENCES context_packs(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    quantity REAL,
    unit VARCHAR(50),
    status material_status DEFAULT 'needed',
    notes TEXT,
    required BOOLEAN DEFAULT true,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Checkpoints
CREATE TABLE checkpoints (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    context_pack_id UUID NOT NULL REFERENCES context_packs(id) ON DELETE CASCADE,
    title VARCHAR(500) NOT NULL,
    description TEXT,
    completed BOOLEAN DEFAULT false,
    completed_at TIMESTAMP WITH TIME ZONE,
    verification_method TEXT,
    order_index INTEGER NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Decisions
CREATE TABLE decisions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    context_pack_id UUID NOT NULL REFERENCES context_packs(id) ON DELETE CASCADE,
    title VARCHAR(500) NOT NULL,
    description TEXT NOT NULL,
    alternatives JSONB,
    rationale TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Constraints
CREATE TABLE constraints (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    context_pack_id UUID NOT NULL REFERENCES context_packs(id) ON DELETE CASCADE,
    type constraint_type NOT NULL,
    description TEXT NOT NULL,
    value TEXT,
    priority INTEGER DEFAULT 1,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Conversation turns
CREATE TABLE conversation_turns (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    node_id UUID NOT NULL REFERENCES task_nodes(id) ON DELETE CASCADE,
    user_message TEXT NOT NULL,
    assistant_response TEXT NOT NULL,
    context_used JSONB,
    model_provider VARCHAR(100),
    model_name VARCHAR(100),
    temperature REAL,
    max_tokens INTEGER,
    prompt_tokens INTEGER,
    completion_tokens INTEGER,
    is_keyframe BOOLEAN DEFAULT false,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Citations
CREATE TABLE citations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    conversation_turn_id UUID NOT NULL REFERENCES conversation_turns(id) ON DELETE CASCADE,
    source_type source_type NOT NULL,
    source_id VARCHAR(255),
    content TEXT NOT NULL,
    relevance_score REAL DEFAULT 0 CHECK (relevance_score >= 0 AND relevance_score <= 1),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Snapshots (keyframes)
CREATE TABLE snapshots (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    node_id UUID NOT NULL REFERENCES task_nodes(id) ON DELETE CASCADE,
    conversation_turn_id UUID REFERENCES conversation_turns(id) ON DELETE SET NULL,
    summary TEXT NOT NULL,
    key_points JSONB,
    decisions JSONB,
    next_steps JSONB,
    risks JSONB,
    state JSONB,
    version INTEGER DEFAULT 1,
    embedding vector(1536), -- OpenAI ada-002 embedding size
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Knowledge base for RAG
CREATE TABLE knowledge_base (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    title VARCHAR(500) NOT NULL,
    content TEXT NOT NULL,
    content_type VARCHAR(100), -- 'recipe', 'tutorial', 'reference', etc.
    metadata JSONB,
    embedding vector(1536),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- User uploaded resources
CREATE TABLE user_resources (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    task_id UUID REFERENCES tasks(id) ON DELETE CASCADE,
    title VARCHAR(500) NOT NULL,
    content TEXT NOT NULL,
    source_url VARCHAR(1000),
    file_path VARCHAR(1000),
    content_type VARCHAR(100),
    embedding vector(1536),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Bookmarks
CREATE TABLE bookmarks (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    conversation_turn_id UUID REFERENCES conversation_turns(id) ON DELETE CASCADE,
    snapshot_id UUID REFERENCES snapshots(id) ON DELETE CASCADE,
    title VARCHAR(500),
    notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    CHECK ((conversation_turn_id IS NOT NULL) != (snapshot_id IS NOT NULL)) -- XOR constraint
);

-- Update root_node_id foreign key after task_nodes table is created
ALTER TABLE tasks ADD FOREIGN KEY (root_node_id) REFERENCES task_nodes(id) ON DELETE SET NULL;
