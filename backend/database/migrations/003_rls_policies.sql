-- Row Level Security policies for multi-tenancy

-- Enable RLS on all user tables
ALTER TABLE tasks ENABLE ROW LEVEL SECURITY;
ALTER TABLE task_nodes ENABLE ROW LEVEL SECURITY;
ALTER TABLE conversation_turns ENABLE ROW LEVEL SECURITY;
ALTER TABLE bookmarks ENABLE ROW LEVEL SECURITY;
ALTER TABLE user_resources ENABLE ROW LEVEL SECURITY;

-- Tasks policies
CREATE POLICY tasks_user_policy ON tasks
    FOR ALL TO authenticated_users
    USING (user_id = current_setting('app.current_user_id')::uuid);

-- Task nodes policies (inherit from task)
CREATE POLICY task_nodes_user_policy ON task_nodes
    FOR ALL TO authenticated_users
    USING (
        EXISTS (
            SELECT 1 FROM tasks 
            WHERE tasks.id = task_nodes.task_id 
            AND tasks.user_id = current_setting('app.current_user_id')::uuid
        )
    );

-- Conversation turns policies (inherit from task via node)
CREATE POLICY conversation_turns_user_policy ON conversation_turns
    FOR ALL TO authenticated_users
    USING (
        EXISTS (
            SELECT 1 FROM task_nodes 
            JOIN tasks ON tasks.id = task_nodes.task_id
            WHERE task_nodes.id = conversation_turns.node_id 
            AND tasks.user_id = current_setting('app.current_user_id')::uuid
        )
    );

-- Bookmarks policies
CREATE POLICY bookmarks_user_policy ON bookmarks
    FOR ALL TO authenticated_users
    USING (user_id = current_setting('app.current_user_id')::uuid);

-- User resources policies
CREATE POLICY user_resources_user_policy ON user_resources
    FOR ALL TO authenticated_users
    USING (user_id = current_setting('app.current_user_id')::uuid);

-- Create authenticated_users role
CREATE ROLE authenticated_users;
