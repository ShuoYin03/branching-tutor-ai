#!/usr/bin/env python3
"""
Database migration script for Branching Tutor AI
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


async def run_migrations():
    """Execute pending database migrations"""
    conn = await asyncpg.connect(DATABASE_URL)
    
    try:
        # Create migrations table if it doesn't exist
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS schema_migrations (
                id SERIAL PRIMARY KEY,
                filename VARCHAR(255) NOT NULL,
                executed_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
            )
        """)
        
        # Get executed migrations
        executed_rows = await conn.fetch(
            "SELECT filename FROM schema_migrations ORDER BY id"
        )
        executed_files = {row['filename'] for row in executed_rows}
        
        # Read migration files
        migrations_dir = Path(__file__).parent.parent / "migrations"
        migration_files = sorted([
            f for f in migrations_dir.glob("*.sql")
            if f.is_file()
        ])
        
        # Execute pending migrations
        for migration_file in migration_files:
            filename = migration_file.name
            if filename not in executed_files:
                print(f"Executing migration: {filename}")
                
                sql_content = migration_file.read_text()
                
                async with conn.transaction():
                    try:
                        await conn.execute(sql_content)
                        await conn.execute(
                            "INSERT INTO schema_migrations (filename) VALUES ($1)",
                            filename
                        )
                        print(f"✓ Migration {filename} completed")
                    except Exception as e:
                        print(f"✗ Migration {filename} failed: {e}")
                        raise
        
        print("All migrations completed successfully")
        
    except Exception as e:
        print(f"Migration failed: {e}")
        sys.exit(1)
    finally:
        await conn.close()


if __name__ == "__main__":
    asyncio.run(run_migrations())
