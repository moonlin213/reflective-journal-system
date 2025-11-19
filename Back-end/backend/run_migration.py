"""
run database migrations
usage: python -m backend.run_migration
"""

from sqlalchemy import text
from backend.app.database import engine

def run_migration():
    """apply audio_blobs timestamp migration"""
    migration_sql = """
    -- add timestamp fields to audio_blobs table
    ALTER TABLE audio_blobs 
    ADD COLUMN IF NOT EXISTS created_at TIMESTAMP DEFAULT NOW(),
    ADD COLUMN IF NOT EXISTS updated_at TIMESTAMP DEFAULT NOW();
    
    -- update existing records with current timestamp
    UPDATE audio_blobs 
    SET created_at = NOW(), updated_at = NOW()
    WHERE created_at IS NULL OR updated_at IS NULL;
    
    -- make fields non-nullable after populating
    ALTER TABLE audio_blobs 
    ALTER COLUMN created_at SET NOT NULL,
    ALTER COLUMN updated_at SET NOT NULL;
    """
    
    try:
        with engine.connect() as conn:
            conn.execute(text(migration_sql))
            conn.commit()
            print("✅ Migration applied successfully: added timestamps to audio_blobs")
    except Exception as e:
        print(f"❌ Migration failed: {e}")
        raise

if __name__ == "__main__":
    run_migration()

