"""
ClipVault Unit Tests
"""

import pytest
import tempfile
import os
from pathlib import Path

from clipvault.config import Config
from clipvault.database import ClipboardDatabase
from clipvault.classifier import ContentClassifier
from clipvault.detector import SensitiveDetector
from clipvault.search import SearchEngine
from clipvault.stats import StatsAnalyzer


class TestConfig:
    """Test configuration management"""
    
    def test_default_config(self):
        """Test default configuration values"""
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = Path(tmpdir) / "config.json"
            config = Config(config_path)
            
            assert config.get("monitor.interval") == 0.5
            assert config.get("monitor.max_history") == 1000
            assert config.get("tui.page_size") == 20
    
    def test_set_and_get(self):
        """Test setting and getting configuration values"""
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = Path(tmpdir) / "config.json"
            config = Config(config_path)
            
            config.set("monitor.interval", 1.0)
            assert config.get("monitor.interval") == 1.0
            
            config.set("tui.theme", "light")
            assert config.get("tui.theme") == "light"


class TestDatabase:
    """Test database operations"""
    
    @pytest.fixture
    def db(self):
        """Create temporary database"""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = Path(tmpdir) / "test.db"
            db = ClipboardDatabase(db_path)
            yield db
            db.close()
    
    def test_add_entry(self, db):
        """Test adding entries"""
        entry_id = db.add_entry(
            content="Hello World",
            content_type="text"
        )
        
        assert entry_id > 0
        
        entry = db.get_entry(entry_id)
        assert entry is not None
        assert entry["content"] == "Hello World"
        assert entry["content_type"] == "text"
    
    def test_duplicate_handling(self, db):
        """Test that duplicates update access count"""
        id1 = db.add_entry("test content", "text")
        id2 = db.add_entry("test content", "text")
        
        assert id1 == id2
        
        entry = db.get_entry(id1)
        assert entry["access_count"] == 2
    
    def test_get_all_entries(self, db):
        """Test retrieving all entries"""
        db.add_entry("entry 1", "text")
        db.add_entry("entry 2", "code")
        db.add_entry("entry 3", "url")
        
        entries = db.get_all_entries(limit=10)
        assert len(entries) == 3
    
    def test_filter_by_type(self, db):
        """Test filtering by content type"""
        db.add_entry("text entry", "text")
        db.add_entry("code entry", "code")
        db.add_entry("url entry", "url")
        
        entries = db.get_all_entries(content_type="code")
        assert len(entries) == 1
        assert entries[0]["content_type"] == "code"
    
    def test_update_entry(self, db):
        """Test updating entries"""
        entry_id = db.add_entry("test", "text")
        
        db.update_entry(entry_id, is_favorite=True)
        
        entry = db.get_entry(entry_id)
        assert entry["is_favorite"] is True
    
    def test_delete_entry(self, db):
        """Test deleting entries"""
        entry_id = db.add_entry("to delete", "text")
        
        result = db.delete_entry(entry_id)
        assert result is True
        
        entry = db.get_entry(entry_id)
        assert entry is None
    
    def test_get_stats(self, db):
        """Test statistics"""
        db.add_entry("entry 1", "text")
        db.add_entry("entry 2", "code", is_sensitive=True)
        db.add_entry("entry 3", "url")
        
        stats = db.get_stats()
        
        assert stats["total_entries"] == 3
        assert stats["sensitive_count"] == 1


class TestClassifier:
    """Test content classification"""
    
    def setup_method(self):
        """Setup classifier"""
        self.classifier = ContentClassifier()
    
    def test_classify_url(self):
        """Test URL classification"""
        content_type, confidence = self.classifier.classify("https://example.com")
        assert content_type == "url"
        assert confidence > 0.9
    
    def test_classify_email(self):
        """Test email classification"""
        content_type, confidence = self.classifier.classify("test@example.com")
        assert content_type == "email"
        assert confidence > 0.9
    
    def test_classify_json(self):
        """Test JSON classification"""
        content_type, confidence = self.classifier.classify('{"key": "value"}')
        assert content_type == "json"
        assert confidence > 0.9
    
    def test_classify_ip(self):
        """Test IP address classification"""
        content_type, confidence = self.classifier.classify("192.168.1.1")
        assert content_type == "ip"
        assert confidence > 0.9
    
    def test_classify_text(self):
        """Test plain text classification"""
        content_type, confidence = self.classifier.classify("Hello, this is plain text")
        assert content_type == "text"


class TestSensitiveDetector:
    """Test sensitive data detection"""
    
    def setup_method(self):
        """Setup detector"""
        self.detector = SensitiveDetector()
    
    def test_detect_api_key(self):
        """Test API key detection"""
        content = "My API key is sk-1234567890abcdefghijklmnop"
        matches = self.detector.detect(content)
        
        assert len(matches) > 0
        assert matches[0].type.value == "api_key"
    
    def test_detect_github_token(self):
        """Test GitHub token detection"""
        content = "ghp_1234567890abcdefghijklmnopqrstuvwxyz"
        matches = self.detector.detect(content)
        
        assert len(matches) > 0
        assert matches[0].type.value == "token"
    
    def test_detect_private_key(self):
        """Test private key detection"""
        content = "-----BEGIN RSA PRIVATE KEY-----\nMIIE..."
        matches = self.detector.detect(content)
        
        assert len(matches) > 0
        assert matches[0].type.value == "private_key"
        assert matches[0].severity == "critical"
    
    def test_no_sensitive_data(self):
        """Test content without sensitive data"""
        content = "This is a normal text without any secrets"
        matches = self.detector.detect(content)
        
        assert len(matches) == 0


class TestSearchEngine:
    """Test search functionality"""
    
    @pytest.fixture
    def search_engine(self):
        """Create search engine with test data"""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = Path(tmpdir) / "test.db"
            db = ClipboardDatabase(db_path)
            
            # Add test entries
            db.add_entry("Hello World", "text")
            db.add_entry("Python code example", "code")
            db.add_entry("https://github.com", "url")
            db.add_entry("test@example.com", "email")
            
            yield SearchEngine(db)
            db.close()
    
    def test_keyword_search(self, search_engine):
        """Test keyword search"""
        results = search_engine.search("Python", mode="keyword")
        
        assert len(results) == 1
        assert "Python" in results[0]["content"]
    
    def test_search_by_type(self, search_engine):
        """Test search with type filter"""
        results = search_engine.search("", content_type="url")
        
        assert len(results) == 1
        assert results[0]["content_type"] == "url"


class TestStatsAnalyzer:
    """Test statistics analysis"""
    
    @pytest.fixture
    def analyzer(self):
        """Create analyzer with test data"""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = Path(tmpdir) / "test.db"
            db = ClipboardDatabase(db_path)
            
            # Add test entries
            db.add_entry("entry 1", "text")
            db.add_entry("entry 2", "code")
            db.add_entry("entry 3", "url")
            db.add_entry("entry 4", "text", is_sensitive=True)
            
            yield StatsAnalyzer(db)
            db.close()
    
    def test_get_overview(self, analyzer):
        """Test overview statistics"""
        stats = analyzer.get_overview()
        
        assert stats["total_entries"] == 4
        assert stats["sensitive_count"] == 1
        assert "by_type" in stats
    
    def test_get_productivity_score(self, analyzer):
        """Test productivity score calculation"""
        result = analyzer.get_productivity_score()
        
        assert "score" in result
        assert "level" in result
        assert 0 <= result["score"] <= 100


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
