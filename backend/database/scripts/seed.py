#!/usr/bin/env python3
"""
Database seeding script for Branching Tutor AI
"""
import os
import sys
import asyncio
import asyncpg
from datetime import datetime
from pathlib import Path

# Add the backend app to Python path
sys.path.append(str(Path(__file__).parent.parent.parent))

from app.core.config import DATABASE_URL


async def seed_database():
    """Seed the database with initial data"""
    conn = await asyncpg.connect(DATABASE_URL)
    
    try:
        print("Starting database seeding...")
        
        # Create a test user
        user_id = await conn.fetchval("""
            INSERT INTO users (id, email, username, password_hash)
            VALUES (gen_random_uuid(), 'demo@example.com', 'demo_user', '$2b$12$demo_hash')
            ON CONFLICT (email) DO UPDATE SET username = EXCLUDED.username
            RETURNING id
        """)
        
        print(f"✓ Created/updated demo user: {user_id}")
        
        # Create a sample task
        task_id = await conn.fetchval("""
            INSERT INTO tasks (id, user_id, title, description, status, difficulty, estimated_duration)
            VALUES (
                gen_random_uuid(), 
                $1, 
                'Learn Python Basics', 
                'A comprehensive introduction to Python programming fundamentals',
                'not_started',
                'beginner',
                120
            )
            ON CONFLICT DO NOTHING
            RETURNING id
        """, user_id)
        
        if task_id:
            print(f"✓ Created sample task: {task_id}")
            
            # Create sample task nodes
            root_node_id = await conn.fetchval("""
                INSERT INTO task_nodes (id, task_id, title, description, status, order_index, is_leaf, estimated_duration)
                VALUES (
                    gen_random_uuid(),
                    $1,
                    'Python Installation and Setup',
                    'Install Python and set up development environment',
                    'not_started',
                    0,
                    false,
                    30
                )
                RETURNING id
            """, task_id)
            
            # Create child nodes
            child_nodes = [
                ("Install Python", "Download and install Python 3.x", 15),
                ("Setup IDE", "Configure VS Code or PyCharm", 15),
            ]
            
            for i, (title, description, duration) in enumerate(child_nodes):
                await conn.execute("""
                    INSERT INTO task_nodes (id, task_id, parent_id, title, description, status, order_index, is_leaf, estimated_duration)
                    VALUES (gen_random_uuid(), $1, $2, $3, $4, 'not_started', $5, true, $6)
                """, task_id, root_node_id, title, description, i, duration)
            
            print(f"✓ Created sample task nodes for task: {task_id}")
        else:
            print("Sample task already exists")
        
        print("Database seeding completed successfully")
        
    except Exception as e:
        print(f"Seeding failed: {e}")
        sys.exit(1)
    finally:
        await conn.close()


if __name__ == "__main__":
    asyncio.run(seed_database())
