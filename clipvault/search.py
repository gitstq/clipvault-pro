"""
ClipVault Search Engine
Advanced search capabilities for clipboard history
"""

import re
from difflib import SequenceMatcher
from typing import Any, Callable, Dict, List, Optional

from .database import ClipboardDatabase


class SearchEngine:
    """Advanced search engine for clipboard history"""
    
    def __init__(self, db: ClipboardDatabase):
        """Initialize search engine with database"""
        self.db = db
    
    def search(
        self,
        query: str,
        mode: str = "keyword",
        content_type: Optional[str] = None,
        case_sensitive: bool = False,
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """
        Search clipboard history
        
        Args:
            query: Search query string
            mode: Search mode - "keyword", "regex", "fuzzy"
            content_type: Filter by content type
            case_sensitive: Case sensitive search
            limit: Maximum results to return
            
        Returns:
            List of matching entries
        """
        if mode == "keyword":
            return self._keyword_search(query, content_type, case_sensitive, limit)
        elif mode == "regex":
            return self._regex_search(query, content_type, limit)
        elif mode == "fuzzy":
            return self._fuzzy_search(query, content_type, limit)
        else:
            return self._keyword_search(query, content_type, case_sensitive, limit)
    
    def _keyword_search(
        self,
        query: str,
        content_type: Optional[str],
        case_sensitive: bool,
        limit: int
    ) -> List[Dict[str, Any]]:
        """Perform keyword search"""
        # Get all entries (with optional type filter)
        all_entries = self.db.get_all_entries(
            limit=1000,
            content_type=content_type
        )
        
        if not case_sensitive:
            query_lower = query.lower()
        
        results = []
        for entry in all_entries:
            content = entry["content"]
            search_content = content if case_sensitive else content.lower()
            search_query = query if case_sensitive else query_lower
            
            if search_query in search_content:
                # Calculate relevance score
                score = self._calculate_keyword_score(search_content, search_query)
                entry["_score"] = score
                entry["_match_type"] = "keyword"
                results.append(entry)
        
        # Sort by relevance score
        results.sort(key=lambda x: x.get("_score", 0), reverse=True)
        return results[:limit]
    
    def _regex_search(
        self,
        pattern: str,
        content_type: Optional[str],
        limit: int
    ) -> List[Dict[str, Any]]:
        """Perform regex search"""
        try:
            compiled = re.compile(pattern, re.IGNORECASE)
        except re.error:
            return []
        
        all_entries = self.db.get_all_entries(
            limit=1000,
            content_type=content_type
        )
        
        results = []
        for entry in all_entries:
            matches = list(compiled.finditer(entry["content"]))
            if matches:
                entry["_score"] = len(matches)
                entry["_match_type"] = "regex"
                entry["_matches"] = [(m.start(), m.end()) for m in matches]
                results.append(entry)
        
        results.sort(key=lambda x: x.get("_score", 0), reverse=True)
        return results[:limit]
    
    def _fuzzy_search(
        self,
        query: str,
        content_type: Optional[str],
        limit: int
    ) -> List[Dict[str, Any]]:
        """Perform fuzzy search using similarity matching"""
        all_entries = self.db.get_all_entries(
            limit=1000,
            content_type=content_type
        )
        
        results = []
        query_lower = query.lower()
        
        for entry in all_entries:
            content_lower = entry["content"].lower()
            
            # Calculate similarity
            similarity = SequenceMatcher(None, query_lower, content_lower).ratio()
            
            # Also check if query appears as substring (partial match)
            if query_lower in content_lower:
                similarity = max(similarity, 0.8)
            
            # Check individual words
            query_words = query_lower.split()
            word_matches = sum(1 for word in query_words if word in content_lower)
            if query_words:
                word_score = word_matches / len(query_words)
                similarity = max(similarity, word_score * 0.7)
            
            if similarity >= 0.3:  # Minimum threshold
                entry["_score"] = similarity
                entry["_match_type"] = "fuzzy"
                results.append(entry)
        
        results.sort(key=lambda x: x.get("_score", 0), reverse=True)
        return results[:limit]
    
    def _calculate_keyword_score(self, content: str, query: str) -> float:
        """Calculate relevance score for keyword match"""
        score = 0.0
        
        # Exact match bonus
        if query == content:
            return 1.0
        
        # Starts with bonus
        if content.startswith(query):
            score += 0.5
        
        # Count occurrences
        count = content.count(query)
        score += min(count * 0.1, 0.3)
        
        # Position bonus (earlier = better)
        pos = content.find(query)
        if pos != -1:
            position_score = 1.0 - (pos / len(content))
            score += position_score * 0.2
        
        # Length ratio (shorter content with match = more relevant)
        length_ratio = len(query) / len(content) if content else 0
        score += length_ratio * 0.2
        
        return min(score, 1.0)
    
    def search_by_date(
        self,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        content_type: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """Search entries by date range"""
        all_entries = self.db.get_all_entries(
            limit=1000,
            content_type=content_type
        )
        
        results = []
        for entry in all_entries:
            created = entry["created_at"]
            
            if start_date and created < start_date:
                continue
            if end_date and created > end_date:
                continue
            
            results.append(entry)
        
        return results[:limit]
    
    def search_favorites(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get all favorite entries"""
        return self.db.get_all_entries(limit=limit, favorites_only=True)
    
    def search_sensitive(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get all sensitive entries"""
        return self.db.get_all_entries(limit=limit, sensitive_only=True)
    
    def search_by_tag(
        self,
        tag: str,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """Search entries by tag"""
        all_entries = self.db.get_all_entries(limit=1000)
        
        results = []
        for entry in all_entries:
            if tag in entry.get("tags", []):
                results.append(entry)
        
        return results[:limit]
    
    def get_recent(self, count: int = 10) -> List[Dict[str, Any]]:
        """Get most recent entries"""
        return self.db.get_all_entries(limit=count)
    
    def get_most_used(self, count: int = 10) -> List[Dict[str, Any]]:
        """Get most frequently accessed entries"""
        all_entries = self.db.get_all_entries(limit=1000)
        
        # Sort by access count
        sorted_entries = sorted(
            all_entries,
            key=lambda x: x.get("access_count", 0),
            reverse=True
        )
        
        return sorted_entries[:count]
