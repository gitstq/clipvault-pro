"""
ClipVault Content Classifier
Intelligently classify clipboard content types
"""

import json
import re
from typing import Tuple


class ContentClassifier:
    """Classify clipboard content into different types"""
    
    # Regex patterns for different content types
    PATTERNS = {
        "url": re.compile(
            r'^(https?:\/\/)?([\da-z\.-]+)\.([a-z\.]{2,6})([\/\w \.-]*)*\/?$',
            re.IGNORECASE
        ),
        "email": re.compile(
            r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        ),
        "ip": re.compile(
            r'^(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}'
            r'(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)$'
        ),
        "phone": re.compile(
            r'^(\+?1?[-.\s]?)?\(?[0-9]{3}\)?[-.\s]?[0-9]{3}[-.\s]?[0-9]{4}$'
        ),
        "path_unix": re.compile(
            r'^(\/[\w.-]+)+\/?$|^(~\/[\w.-]+)+\/?$'
        ),
        "path_windows": re.compile(
            r'^[A-Za-z]:\\[\w\\.-]+$'
        ),
        "json_object": re.compile(r'^\s*\{.*\}\s*$', re.DOTALL),
        "json_array": re.compile(r'^\s*\[.*\]\s*$', re.DOTALL),
        "command": re.compile(
            r'^(sudo\s+)?[\w\-]+(\s+[\w\-\./]+)*(\s*[\|&;>]\s*[\w\-]+)*$'
        ),
        "code_python": re.compile(
            r'^(def |class |import |from |if __name__|print\(|return |for |while )',
            re.MULTILINE
        ),
        "code_javascript": re.compile(
            r'^(function |const |let |var |export |import |async |await |console\.log)',
            re.MULTILINE
        ),
        "code_shell": re.compile(
            r'^#!/bin/(bash|sh|zsh)|^\s*(echo|export|source|alias|function)\s',
            re.MULTILINE
        ),
        "code_sql": re.compile(
            r'^\s*(SELECT|INSERT|UPDATE|DELETE|CREATE|ALTER|DROP)\s',
            re.IGNORECASE | re.MULTILINE
        ),
        "markdown": re.compile(
            r'^#{1,6}\s|^\*\*|^\*|^\-|^\d+\.|^\[.*\]\(.*\)',
            re.MULTILINE
        ),
        "html": re.compile(
            r'<(!DOCTYPE|html|head|body|div|span|p|a|script|style)',
            re.IGNORECASE
        ),
        "yaml": re.compile(
            r'^[\w-]+:\s*[\w\s\-:]*$|^\s*- \w+',
            re.MULTILINE
        ),
        "xml": re.compile(r'^\s*<\?xml|^\s*<[\w-]+>', re.IGNORECASE),
        "base64": re.compile(
            r'^[A-Za-z0-9+/]{20,}={0,2}$'
        ),
        "uuid": re.compile(
            r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$',
            re.IGNORECASE
        ),
        "date_iso": re.compile(
            r'^\d{4}-\d{2}-\d{2}(T\d{2}:\d{2}:\d{2})?'
        ),
        "number": re.compile(
            r'^-?\d+\.?\d*$'
        ),
        "hex_color": re.compile(
            r'^#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})$'
        ),
    }
    
    # Priority order for classification
    TYPE_PRIORITY = [
        "url",
        "email",
        "ip",
        "uuid",
        "phone",
        "hex_color",
        "date_iso",
        "number",
        "base64",
        "path",
        "json",
        "yaml",
        "xml",
        "html",
        "markdown",
        "code",
        "command",
        "text",
    ]
    
    def __init__(self):
        """Initialize classifier"""
        pass
    
    def classify(self, content: str) -> Tuple[str, float]:
        """
        Classify content and return (type, confidence)
        
        Args:
            content: The clipboard content to classify
            
        Returns:
            Tuple of (content_type, confidence_score)
        """
        if not content or not content.strip():
            return ("text", 0.5)
        
        content = content.strip()
        
        # Try each pattern type
        scores = {}
        
        # URL check
        if self.PATTERNS["url"].match(content):
            scores["url"] = 0.95
        
        # Email check
        if self.PATTERNS["email"].match(content):
            scores["email"] = 0.95
        
        # IP address check
        if self.PATTERNS["ip"].match(content):
            scores["ip"] = 0.95
        
        # Phone check
        if self.PATTERNS["phone"].match(content):
            scores["phone"] = 0.90
        
        # UUID check
        if self.PATTERNS["uuid"].match(content):
            scores["uuid"] = 0.95
        
        # Date check
        if self.PATTERNS["date_iso"].match(content):
            scores["date_iso"] = 0.90
        
        # Number check
        if self.PATTERNS["number"].match(content):
            scores["number"] = 0.85
        
        # Hex color check
        if self.PATTERNS["hex_color"].match(content):
            scores["hex_color"] = 0.90
        
        # Base64 check
        if self.PATTERNS["base64"].match(content):
            scores["base64"] = 0.80
        
        # Path checks
        if self.PATTERNS["path_unix"].match(content) or \
           self.PATTERNS["path_windows"].match(content):
            scores["path"] = 0.85
        
        # JSON check
        if self._is_valid_json(content):
            scores["json"] = 0.95
        
        # YAML check
        if self.PATTERNS["yaml"].match(content) and not scores.get("json"):
            scores["yaml"] = 0.75
        
        # XML check
        if self.PATTERNS["xml"].match(content):
            scores["xml"] = 0.90
        
        # HTML check
        if self.PATTERNS["html"].match(content):
            scores["html"] = 0.85
        
        # Markdown check
        if self.PATTERNS["markdown"].match(content):
            scores["markdown"] = 0.80
        
        # Code checks
        code_score = self._check_code(content)
        if code_score > 0:
            scores["code"] = code_score
        
        # Command check
        if self.PATTERNS["command"].match(content) and not scores.get("code"):
            scores["command"] = 0.70
        
        # Return highest scoring type
        if scores:
            best_type = max(scores, key=scores.get)
            return (best_type, scores[best_type])
        
        return ("text", 0.5)
    
    def _is_valid_json(self, content: str) -> bool:
        """Check if content is valid JSON"""
        try:
            json.loads(content)
            return True
        except (json.JSONDecodeError, ValueError):
            return False
    
    def _check_code(self, content: str) -> float:
        """Check if content looks like code"""
        # Check for common code patterns
        code_indicators = 0
        total_checks = 0
        
        # Python indicators
        if self.PATTERNS["code_python"].search(content):
            code_indicators += 1
        total_checks += 1
        
        # JavaScript indicators
        if self.PATTERNS["code_javascript"].search(content):
            code_indicators += 1
        total_checks += 1
        
        # Shell indicators
        if self.PATTERNS["code_shell"].search(content):
            code_indicators += 1
        total_checks += 1
        
        # SQL indicators
        if self.PATTERNS["code_sql"].search(content):
            code_indicators += 1
        total_checks += 1
        
        # Additional code indicators
        if "{" in content and "}" in content:
            code_indicators += 0.5
        total_checks += 1
        
        if "(" in content and ")" in content:
            code_indicators += 0.3
        total_checks += 1
        
        if ";" in content or "    " in content or "\t" in content:
            code_indicators += 0.3
        total_checks += 1
        
        return code_indicators / total_checks if total_checks > 0 else 0
    
    def get_type_icon(self, content_type: str) -> str:
        """Get icon for content type"""
        icons = {
            "url": "🔗",
            "email": "📧",
            "ip": "🌐",
            "phone": "📞",
            "uuid": "🔑",
            "date_iso": "📅",
            "number": "🔢",
            "hex_color": "🎨",
            "base64": "📦",
            "path": "📁",
            "json": "📋",
            "yaml": "📄",
            "xml": "📄",
            "html": "🌐",
            "markdown": "📝",
            "code": "💻",
            "command": "⚡",
            "text": "📝",
        }
        return icons.get(content_type, "📄")
    
    def get_type_color(self, content_type: str) -> str:
        """Get color for content type"""
        colors = {
            "url": "blue",
            "email": "cyan",
            "ip": "magenta",
            "phone": "green",
            "uuid": "yellow",
            "date_iso": "green",
            "number": "cyan",
            "hex_color": "magenta",
            "base64": "red",
            "path": "yellow",
            "json": "green",
            "yaml": "blue",
            "xml": "blue",
            "html": "magenta",
            "markdown": "cyan",
            "code": "yellow",
            "command": "green",
            "text": "white",
        }
        return colors.get(content_type, "white")
