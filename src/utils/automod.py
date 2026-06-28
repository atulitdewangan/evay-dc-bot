"""
Auto-moderation module for spam detection
"""
import logging
from collections import defaultdict
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class AutoModCache:
    """In-memory cache for spam detection"""
    
    def __init__(self, max_messages_per_user: int = 4):
        self.cache = defaultdict(list)  # {user_id: [(message, timestamp), ...]}
        self.max_messages = max_messages_per_user
        self.timeout_cache = {}  # {user_id: timeout_end_time}
    
    def add_message(self, user_id: int, message: str) -> bool:
        """
        Add a message to the cache. Returns True if spam detected (3 identical messages).
        """
        current_time = datetime.now()
        
        # Clean old messages (older than 60 seconds)
        self.cache[user_id] = [
            (msg, ts) for msg, ts in self.cache[user_id]
            if (current_time - ts).total_seconds() < 60
        ]
        
        # Enforce max cache limit
        if len(self.cache[user_id]) >= self.max_messages:
            self.cache[user_id].pop(0)
        
        self.cache[user_id].append((message, current_time))
        
        # Check for 3 identical messages in a row
        if len(self.cache[user_id]) >= 3:
            last_three = self.cache[user_id][-3:]
            if last_three[0][0] == last_three[1][0] == last_three[2][0]:
                logger.warning(f"Spam detected from user {user_id}: 3 identical messages")
                return True
        
        return False
    
    def is_user_timed_out(self, user_id: int) -> bool:
        """Check if user is currently timed out"""
        if user_id not in self.timeout_cache:
            return False
        
        if datetime.now() > self.timeout_cache[user_id]:
            del self.timeout_cache[user_id]
            return False
        
        return True
    
    def timeout_user(self, user_id: int, duration_seconds: int = 300):
        """Set a timeout for a user"""
        self.timeout_cache[user_id] = datetime.now() + timedelta(seconds=duration_seconds)
        logger.info(f"User {user_id} timed out for {duration_seconds} seconds")
    
    def clear_cache(self):
        """Clear all cache"""
        self.cache.clear()
        self.timeout_cache.clear()
