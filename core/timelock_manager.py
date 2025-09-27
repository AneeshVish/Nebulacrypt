"""
TimeLock Manager - Manages time-based access restrictions.

This module provides functionality to enforce time-based restrictions
on decryption operations.
"""
import time
from datetime import datetime, timedelta

class TimeLockManager:
    """Manages time-based access restrictions for encrypted data."""
    
    def __init__(self):
        """Initialize the time lock manager."""
        self.locks = {}
    
    def create_lock(self, lock_id: str, unlock_time: datetime) -> bool:
        """
        Create a time-based lock.
        
        Args:
            lock_id: Unique identifier for the lock
            unlock_time: Datetime when the lock should be released
            
        Returns:
            bool: True if lock was created successfully
        """
        self.locks[lock_id] = {
            'unlock_time': unlock_time,
            'created_at': datetime.now()
        }
        return True
    
    def check_lock(self, lock_id: str) -> bool:
        """
        Check if a lock is currently active.
        
        Args:
            lock_id: ID of the lock to check
            
        Returns:
            bool: True if the lock is active (time has not passed), False otherwise
        """
        if lock_id not in self.locks:
            return False
            
        lock = self.locks[lock_id]
        return datetime.now() < lock['unlock_time']
    
    def time_until_unlock(self, lock_id: str) -> timedelta:
        """
        Get the time remaining until a lock is released.
        
        Args:
            lock_id: ID of the lock to check
            
        Returns:
            timedelta: Time remaining until unlock, or zero if already unlocked
        """
        if lock_id not in self.locks:
            return timedelta()
            
        lock = self.locks[lock_id]
        remaining = lock['unlock_time'] - datetime.now()
        return max(remaining, timedelta())
    
    def release_lock(self, lock_id: str) -> bool:
        """
        Release a lock before its scheduled time.
        
        Args:
            lock_id: ID of the lock to release
            
        Returns:
            bool: True if lock was released, False if it didn't exist
        """
        if lock_id in self.locks:
            del self.locks[lock_id]
            return True
        return False
