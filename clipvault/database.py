"""
ClipVault Database Management
"""

import sqlite3
import threading
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


class ClipboardDatabase:
    """SQLite database manager for clipboard history"""
    
    # Content types
    TYPE_TEXT = "text"
    TYPE_CODE = "code"
    TYPE_URL = "url"
    TYPE_EMAIL = "email"
    TYPE_JSON = "json"
    TYPE_COMMAND = "command"
    TYPE_PATH = "path"
    TYPE_IP = "ip"
    TYPE_PHONE = "phone"
    TYPE_UNKNOWN = "unknown"
    
    def __init__(self, db_path: Path):
        """Initialize database connection"""
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._local = threading.local()
        self._init_db()
    
    def _get_connection(self) -> sqlite3.Connection:
        """Get thread-local database connection"""
        if not hasattr(self._local, "connection"):
            self._local.connection = sqlite3.connect(
                str(self.db_path),
                check_same_thread=False
            )
            self._local.connection.row_factory = sqlite3.Row
        return self._local.connection
    
    def _init_db(self) -> None:
        """Initialize database schema"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        # Create clipboard history table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS clipboard_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                content TEXT NOT NULL,
                content_type TEXT DEFAULT 'text',
                content_hash TEXT NOT NULL,
                is_sensitive INTEGER DEFAULT 0,
                is_favorite INTEGER DEFAULT 0,
                tags TEXT DEFAULT '',
                char_count INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                access_count INTEGER DEFAULT 1
            )
        """)
        
        # Create indexes for better query performance
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_content_hash 
            ON clipboard_history(content_hash)
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_created_at 
            ON clipboard_history(created_at DESC)
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_content_type 
            ON clipboard_history(content_type)
        """)
        
        # Create tags table for better tag management
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tags (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                color TEXT DEFAULT '#3498db',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        conn.commit()
    
    def _hash_content(self, content: str) -> str:
        """Generate hash for content deduplication"""
        import hashlib
        return hashlib.sha256(content.encode('utf-8')).hexdigest()[:16]
    
    def add_entry(
        self,
        content: str,
        content_type: str = TYPE_TEXT,
        is_sensitive: bool = False,
        tags: Optional[List[str]] = None
    ) -> int:
        """Add a new clipboard entry"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        content_hash = self._hash_content(content)
        char_count = len(content)
        tags_str = ",".join(tags) if tags else ""
        
        # Check if content already exists
        cursor.execute(
            "SELECT id, access_count FROM clipboard_history WHERE content_hash = ?",
            (content_hash,)
        )
        existing = cursor.fetchone()
        
        if existing:
            # Update access count and timestamp
            cursor.execute(
                """
                UPDATE clipboard_history 
                SET access_count = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
                """,
                (existing["access_count"] + 1, existing["id"])
            )
            conn.commit()
            return existing["id"]
        
        # Insert new entry
        cursor.execute(
            """
            INSERT INTO clipboard_history 
            (content, content_type, content_hash, is_sensitive, tags, char_count)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (content, content_type, content_hash, int(is_sensitive), tags_str, char_count)
        )
        
        entry_id = cursor.lastrowid
        conn.commit()
        return entry_id
    
    def get_entry(self, entry_id: int) -> Optional[Dict[str, Any]]:
        """Get a single entry by ID"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM clipboard_history WHERE id = ?", (entry_id,))
        row = cursor.fetchone()
        
        if row:
            return self._row_to_dict(row)
        return None
    
    def get_all_entries(
        self,
        limit: int = 100,
        offset: int = 0,
        content_type: Optional[str] = None,
        favorites_only: bool = False,
        sensitive_only: bool = False
    ) -> List[Dict[str, Any]]:
        """Get all entries with optional filters"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        query = "SELECT * FROM clipboard_history WHERE 1=1"
        params: List[Any] = []
        
        if content_type:
            query += " AND content_type = ?"
            params.append(content_type)
        
        if favorites_only:
            query += " AND is_favorite = 1"
        
        if sensitive_only:
            query += " AND is_sensitive = 1"
        
        query += " ORDER BY created_at DESC LIMIT ? OFFSET ?"
        params.extend([limit, offset])
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        
        return [self._row_to_dict(row) for row in rows]
    
    def search_entries(
        self,
        query: str,
        search_type: str = "keyword",
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """Search entries by content"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        if search_type == "keyword":
            cursor.execute(
                """
                SELECT * FROM clipboard_history 
                WHERE content LIKE ? 
                ORDER BY created_at DESC LIMIT ?
                """,
                (f"%{query}%", limit)
            )
        elif search_type == "regex":
            # Use REGEXP for regex search (requires Python function)
            cursor.execute(
                """
                SELECT * FROM clipboard_history 
                WHERE content REGEXP ? 
                ORDER BY created_at DESC LIMIT ?
                """,
                (query, limit)
            )
        else:
            cursor.execute(
                """
                SELECT * FROM clipboard_history 
                WHERE content LIKE ? 
                ORDER BY created_at DESC LIMIT ?
                """,
                (f"%{query}%", limit)
            )
        
        rows = cursor.fetchall()
        return [self._row_to_dict(row) for row in rows]
    
    def update_entry(
        self,
        entry_id: int,
        is_favorite: Optional[bool] = None,
        tags: Optional[List[str]] = None,
        content_type: Optional[str] = None
    ) -> bool:
        """Update an entry"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        updates = []
        params = []
        
        if is_favorite is not None:
            updates.append("is_favorite = ?")
            params.append(int(is_favorite))
        
        if tags is not None:
            updates.append("tags = ?")
            params.append(",".join(tags))
        
        if content_type is not None:
            updates.append("content_type = ?")
            params.append(content_type)
        
        if not updates:
            return False
        
        updates.append("updated_at = CURRENT_TIMESTAMP")
        params.append(entry_id)
        
        cursor.execute(
            f"UPDATE clipboard_history SET {', '.join(updates)} WHERE id = ?",
            params
        )
        
        conn.commit()
        return cursor.rowcount > 0
    
    def delete_entry(self, entry_id: int) -> bool:
        """Delete an entry"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM clipboard_history WHERE id = ?", (entry_id,))
        conn.commit()
        
        return cursor.rowcount > 0
    
    def clear_history(self, before_days: Optional[int] = None) -> int:
        """Clear history, optionally only entries older than specified days"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        if before_days:
            cursor.execute(
                """
                DELETE FROM clipboard_history 
                WHERE created_at < datetime('now', ?)
                """,
                (f"-{before_days} days",)
            )
        else:
            cursor.execute("DELETE FROM clipboard_history")
        
        conn.commit()
        return cursor.rowcount
    
    def get_stats(self) -> Dict[str, Any]:
        """Get statistics about clipboard history"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        stats = {}
        
        # Total entries
        cursor.execute("SELECT COUNT(*) as count FROM clipboard_history")
        stats["total_entries"] = cursor.fetchone()["count"]
        
        # Entries by type
        cursor.execute(
            """
            SELECT content_type, COUNT(*) as count 
            FROM clipboard_history 
            GROUP BY content_type
            """
        )
        stats["by_type"] = {row["content_type"]: row["count"] for row in cursor.fetchall()}
        
        # Sensitive entries
        cursor.execute(
            "SELECT COUNT(*) as count FROM clipboard_history WHERE is_sensitive = 1"
        )
        stats["sensitive_count"] = cursor.fetchone()["count"]
        
        # Favorite entries
        cursor.execute(
            "SELECT COUNT(*) as count FROM clipboard_history WHERE is_favorite = 1"
        )
        stats["favorite_count"] = cursor.fetchone()["count"]
        
        # Most accessed
        cursor.execute(
            """
            SELECT content, access_count 
            FROM clipboard_history 
            ORDER BY access_count DESC LIMIT 5
            """
        )
        stats["most_accessed"] = [
            {"content": row["content"][:50], "count": row["access_count"]}
            for row in cursor.fetchall()
        ]
        
        return stats
    
    def _row_to_dict(self, row: sqlite3.Row) -> Dict[str, Any]:
        """Convert database row to dictionary"""
        return {
            "id": row["id"],
            "content": row["content"],
            "content_type": row["content_type"],
            "content_hash": row["content_hash"],
            "is_sensitive": bool(row["is_sensitive"]),
            "is_favorite": bool(row["is_favorite"]),
            "tags": row["tags"].split(",") if row["tags"] else [],
            "char_count": row["char_count"],
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
            "access_count": row["access_count"],
        }
    
    def close(self) -> None:
        """Close database connection"""
        if hasattr(self._local, "connection"):
            self._local.connection.close()
            del self._local.connection
