-- Create indexes for performance
CREATE INDEX idx_tasks_user_id ON tasks(user_id);
CREATE INDEX idx_tasks_status ON tasks(status);

CREATE INDEX idx_task_nodes_task_id ON task_nodes(task_id);
CREATE INDEX idx_task_nodes_parent_id ON task_nodes(parent_id);
CREATE INDEX idx_task_nodes_status ON task_nodes(status);

CREATE INDEX idx_node_dependencies_from_node ON node_dependencies(from_node_id);
CREATE INDEX idx_node_dependencies_to_node ON node_dependencies(to_node_id);

CREATE INDEX idx_conversation_turns_node_id ON conversation_turns(node_id);
CREATE INDEX idx_conversation_turns_created_at ON conversation_turns(created_at);
CREATE INDEX idx_conversation_turns_keyframe ON conversation_turns(is_keyframe) WHERE is_keyframe = true;

CREATE INDEX idx_citations_conversation_turn ON citations(conversation_turn_id);
CREATE INDEX idx_citations_source_type ON citations(source_type);

CREATE INDEX idx_snapshots_node_id ON snapshots(node_id);
CREATE INDEX idx_snapshots_created_at ON snapshots(created_at);

-- Vector similarity search indexes
CREATE INDEX idx_snapshots_embedding ON snapshots USING ivfflat (embedding vector_cosine_ops);
CREATE INDEX idx_knowledge_base_embedding ON knowledge_base USING ivfflat (embedding vector_cosine_ops);
CREATE INDEX idx_user_resources_embedding ON user_resources USING ivfflat (embedding vector_cosine_ops);

-- Full text search indexes
CREATE INDEX idx_knowledge_base_content_fts ON knowledge_base USING gin(to_tsvector('english', content));
CREATE INDEX idx_user_resources_content_fts ON user_resources USING gin(to_tsvector('english', content));
CREATE INDEX idx_conversation_turns_content_fts ON conversation_turns USING gin(to_tsvector('english', user_message || ' ' || assistant_response));

CREATE INDEX idx_facts_content_fts ON facts USING gin(to_tsvector('english', content));
CREATE INDEX idx_materials_name_fts ON materials USING gin(to_tsvector('english', name));

-- Composite indexes for common queries
CREATE INDEX idx_task_nodes_task_status ON task_nodes(task_id, status);
CREATE INDEX idx_context_packs_node_id ON context_packs(node_id);
CREATE INDEX idx_bookmarks_user_created ON bookmarks(user_id, created_at DESC);
