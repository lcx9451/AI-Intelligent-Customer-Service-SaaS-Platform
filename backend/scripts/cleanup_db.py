"""Clean up orphaned enum and reset migration state."""
import asyncio
import asyncpg


async def main():
    conn = await asyncpg.connect(
        host="localhost",
        port=5432,
        user="postgres",
        password="123456",
    )
    
    # Drop everything related to migration 003 that may have partially run
    await conn.execute("DROP TABLE IF EXISTS marketing_strategies CASCADE")
    await conn.execute("DROP TYPE IF EXISTS marketing_strategy_type_enum CASCADE")
    
    # Also drop migration 002 tables that may exist
    tables_to_drop = ["ai_prompts", "templates", "customers", "audit_logs", "api_keys"]
    for table in tables_to_drop:
        await conn.execute(f"DROP TABLE IF EXISTS {table} CASCADE")
    
    await conn.execute("DROP TYPE IF EXISTS prompt_type_enum CASCADE")
    await conn.execute("DROP TYPE IF EXISTS template_category_enum CASCADE")
    
    # Drop migration 001 tables
    tables_001 = ["users", "sessions", "messages", "tickets"]
    for table in tables_001:
        await conn.execute(f"DROP TABLE IF EXISTS {table} CASCADE")
    
    await conn.execute("DROP TYPE IF EXISTS user_role_enum CASCADE")
    await conn.execute("DROP TYPE IF EXISTS session_status_enum CASCADE")
    await conn.execute("DROP TYPE IF EXISTS channel_type_enum CASCADE")
    await conn.execute("DROP TYPE IF EXISTS ticket_priority_enum CASCADE")
    await conn.execute("DROP TYPE IF EXISTS ticket_status_enum CASCADE")
    await conn.execute("DROP TYPE IF EXISTS ticket_category_enum CASCADE")
    
    # Drop alembic version table
    await conn.execute("DROP TABLE IF EXISTS alembic_version CASCADE")
    
    print("All tables and types dropped")
    await conn.close()


asyncio.run(main())
