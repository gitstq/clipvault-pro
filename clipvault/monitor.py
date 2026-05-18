"""
ClipVault Clipboard Monitor
Monitor clipboard changes in background
"""

import threading
import time
from typing import Callable, Optional

from .classifier import ContentClassifier
from .config import Config
from .database import ClipboardDatabase
from .detector import SensitiveDetector


class ClipboardMonitor:
    """Monitor clipboard for changes and record history"""
    
    def __init__(
        self,
        db: ClipboardDatabase,
        config: Config,
        on_new_content: Optional[Callable[[str, str], None]] = None,
        on_sensitive_detected: Optional[Callable[[str, list], None]] = None
    ):
        """
        Initialize clipboard monitor
        
        Args:
            db: Database instance
            config: Configuration instance
            on_new_content: Callback when new content is detected
            on_sensitive_detected: Callback when sensitive data is detected
        """
        self.db = db
        self.config = config
        self.on_new_content = on_new_content
        self.on_sensitive_detected = on_sensitive_detected
        
        self.classifier = ContentClassifier()
        self.detector = SensitiveDetector()
        
        self._running = False
        self._thread: Optional[threading.Thread] = None
        self._last_content = ""
        self._pyperclip = None
    
    def _get_clipboard_module(self):
        """Lazy load pyperclip module"""
        if self._pyperclip is None:
            try:
                import pyperclip
                self._pyperclip = pyperclip
            except ImportError:
                raise ImportError(
                    "pyperclip is required for clipboard monitoring. "
                    "Install it with: pip install pyperclip"
                )
        return self._pyperclip
    
    def start(self) -> None:
        """Start monitoring clipboard"""
        if self._running:
            return
        
        self._running = True
        self._thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self._thread.start()
    
    def stop(self) -> None:
        """Stop monitoring clipboard"""
        self._running = False
        if self._thread:
            self._thread.join(timeout=2)
            self._thread = None
    
    def _monitor_loop(self) -> None:
        """Main monitoring loop"""
        pyperclip = self._get_clipboard_module()
        interval = self.config.monitor_interval
        
        while self._running:
            try:
                content = pyperclip.paste()
                
                if content and content != self._last_content:
                    self._last_content = content
                    self._process_content(content)
                
            except Exception:
                pass
            
            time.sleep(interval)
    
    def _process_content(self, content: str) -> None:
        """Process new clipboard content"""
        # Classify content type
        content_type, confidence = self.classifier.classify(content)
        
        # Detect sensitive data
        is_sensitive = False
        sensitive_matches = []
        
        if self.config.get("detection.sensitive_patterns", True):
            sensitive_matches = self.detector.detect(content)
            is_sensitive = len(sensitive_matches) > 0
        
        # Add to database
        entry_id = self.db.add_entry(
            content=content,
            content_type=content_type,
            is_sensitive=is_sensitive
        )
        
        # Callbacks
        if self.on_new_content:
            try:
                self.on_new_content(content, content_type)
            except Exception:
                pass
        
        if is_sensitive and self.on_sensitive_detected:
            try:
                self.on_sensitive_detected(content, sensitive_matches)
            except Exception:
                pass
    
    def get_current_clipboard(self) -> str:
        """Get current clipboard content"""
        pyperclip = self._get_clipboard_module()
        try:
            return pyperclip.paste()
        except Exception:
            return ""
    
    def set_clipboard(self, content: str) -> bool:
        """Set clipboard content"""
        pyperclip = self._get_clipboard_module()
        try:
            pyperclip.copy(content)
            self._last_content = content
            return True
        except Exception:
            return False
    
    def is_running(self) -> bool:
        """Check if monitor is running"""
        return self._running
    
    def get_status(self) -> dict:
        """Get monitor status"""
        return {
            "running": self._running,
            "interval": self.config.monitor_interval,
            "max_history": self.config.max_history,
        }
