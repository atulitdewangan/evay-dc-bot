"""
Database management module for activity tracking
"""
import sqlite3
import logging
from datetime import datetime, timedelta
from pathlib import Path

logger = logging.getLogger(__name__)

class DatabaseManager:
    def __init__(self, db_path: str = "data/evay_activity.db"):
        self.db_path = db_path
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self.init_db()
    
    def init_db(self):
        """Initialize database with required tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # User activity table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_activity (
                user_id INTEGER PRIMARY KEY,
                last_message_timestamp REAL NOT NULL,
                created_at REAL NOT NULL
            )
        """)
        
        conn.commit()
        conn.close()
        logger.info(f"Database initialized at {self.db_path}")
    
    def log_user_activity(self, user_id: int):
        """Log the timestamp of a user's last message"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        timestamp = datetime.now().timestamp()
        
        cursor.execute("""
            INSERT OR REPLACE INTO user_activity (user_id, last_message_timestamp, created_at)
            VALUES (?, ?, COALESCE((SELECT created_at FROM user_activity WHERE user_id = ?), ?))
        """, (user_id, timestamp, user_id, timestamp))
        
        conn.commit()
        conn.close()
    
    def get_inactive_users(self, days: int = 90) -> list:
        """Get list of users inactive for more than specified days"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cutoff_time = (datetime.now() - timedelta(days=days)).timestamp()
        
        cursor.execute("""
            SELECT user_id, last_message_timestamp
            FROM user_activity
            WHERE last_message_timestamp < ?
            ORDER BY last_message_timestamp DESC
        """, (cutoff_time,))
        
        results = cursor.fetchall()
        conn.close()
        
        return results
    
    def prune_old_records(self, days: int = 90):
        """Remove records older than specified days"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cutoff_time = (datetime.now() - timedelta(days=days)).timestamp()
        
        cursor.execute("DELETE FROM user_activity WHERE last_message_timestamp < ?", (cutoff_time,))
        
        deleted_count = cursor.rowcount
        conn.commit()
        conn.close()
        
        logger.info(f"Pruned {deleted_count} records older than {days} days")
        return deleted_count
