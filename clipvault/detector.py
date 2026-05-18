"""
ClipVault Sensitive Data Detector
Detect sensitive information in clipboard content
"""

import re
from dataclasses import dataclass
from enum import Enum
from typing import List, Optional


class SensitiveType(Enum):
    """Types of sensitive data"""
    API_KEY = "api_key"
    PASSWORD = "password"
    SECRET_KEY = "secret_key"
    TOKEN = "token"
    PRIVATE_KEY = "private_key"
    CREDIT_CARD = "credit_card"
    SSN = "ssn"
    AWS_KEY = "aws_key"
    DATABASE_URL = "database_url"
    JWT = "jwt"


@dataclass
class SensitiveMatch:
    """Represents a detected sensitive data match"""
    type: SensitiveType
    pattern_name: str
    value_preview: str
    start_pos: int
    end_pos: int
    severity: str  # "high", "medium", "low"
    description: str


class SensitiveDetector:
    """Detect sensitive information in clipboard content"""
    
    # Patterns for sensitive data detection
    SENSITIVE_PATTERNS = [
        # API Keys
        (
            "openai_api_key",
            SensitiveType.API_KEY,
            r'sk-[a-zA-Z0-9]{20,}',
            "high",
            "OpenAI API Key detected"
        ),
        (
            "anthropic_api_key",
            SensitiveType.API_KEY,
            r'sk-ant-[a-zA-Z0-9\-]{20,}',
            "high",
            "Anthropic API Key detected"
        ),
        (
            "google_api_key",
            SensitiveType.API_KEY,
            r'AIza[a-zA-Z0-9\-_]{35}',
            "high",
            "Google API Key detected"
        ),
        (
            "github_token",
            SensitiveType.TOKEN,
            r'ghp_[a-zA-Z0-9]{36}',
            "high",
            "GitHub Personal Access Token detected"
        ),
        (
            "github_oauth",
            SensitiveType.TOKEN,
            r'gho_[a-zA-Z0-9]{36}',
            "high",
            "GitHub OAuth Token detected"
        ),
        (
            "github_app_token",
            SensitiveType.TOKEN,
            r'ghu_[a-zA-Z0-9]{36}',
            "high",
            "GitHub App Token detected"
        ),
        (
            "slack_token",
            SensitiveType.TOKEN,
            r'xox[baprs]-[0-9]{10,}-[a-zA-Z0-9]{24}',
            "high",
            "Slack Token detected"
        ),
        (
            "stripe_key",
            SensitiveType.API_KEY,
            r'sk_live_[a-zA-Z0-9]{24,}',
            "high",
            "Stripe API Key detected"
        ),
        (
            "stripe_publishable",
            SensitiveType.API_KEY,
            r'pk_live_[a-zA-Z0-9]{24,}',
            "medium",
            "Stripe Publishable Key detected"
        ),
        
        # AWS Keys
        (
            "aws_access_key",
            SensitiveType.AWS_KEY,
            r'AKIA[0-9A-Z]{16}',
            "high",
            "AWS Access Key ID detected"
        ),
        (
            "aws_secret_key",
            SensitiveType.SECRET_KEY,
            r'(?i)aws(.{0,20})?[\'\"]?[0-9a-zA-Z\/+]{40}[\'\"]?',
            "high",
            "AWS Secret Key detected"
        ),
        
        # Private Keys
        (
            "rsa_private_key",
            SensitiveType.PRIVATE_KEY,
            r'-----BEGIN RSA PRIVATE KEY-----',
            "critical",
            "RSA Private Key detected"
        ),
        (
            "private_key",
            SensitiveType.PRIVATE_KEY,
            r'-----BEGIN PRIVATE KEY-----',
            "critical",
            "Private Key detected"
        ),
        (
            "pgp_private_key",
            SensitiveType.PRIVATE_KEY,
            r'-----BEGIN PGP PRIVATE KEY BLOCK-----',
            "critical",
            "PGP Private Key detected"
        ),
        
        # Database URLs
        (
            "postgres_url",
            SensitiveType.DATABASE_URL,
            r'postgres(ql)?://[^:]+:[^@]+@[^/]+',
            "high",
            "PostgreSQL Connection URL detected"
        ),
        (
            "mysql_url",
            SensitiveType.DATABASE_URL,
            r'mysql://[^:]+:[^@]+@[^/]+',
            "high",
            "MySQL Connection URL detected"
        ),
        (
            "mongodb_url",
            SensitiveType.DATABASE_URL,
            r'mongodb(\+srv)?://[^:]+:[^@]+@[^/]+',
            "high",
            "MongoDB Connection URL detected"
        ),
        (
            "redis_url",
            SensitiveType.DATABASE_URL,
            r'redis://[^:]*:[^@]+@[^/]+',
            "high",
            "Redis Connection URL detected"
        ),
        
        # JWT Tokens
        (
            "jwt_token",
            SensitiveType.JWT,
            r'eyJ[a-zA-Z0-9\-_]+\.eyJ[a-zA-Z0-9\-_]+\.[a-zA-Z0-9\-_]+',
            "high",
            "JWT Token detected"
        ),
        
        # Credit Cards
        (
            "visa_card",
            SensitiveType.CREDIT_CARD,
            r'4[0-9]{12}(?:[0-9]{3})?',
            "high",
            "Visa Card Number detected"
        ),
        (
            "mastercard",
            SensitiveType.CREDIT_CARD,
            r'5[1-5][0-9]{14}',
            "high",
            "MasterCard Number detected"
        ),
        (
            "amex_card",
            SensitiveType.CREDIT_CARD,
            r'3[47][0-9]{13}',
            "high",
            "American Express Card Number detected"
        ),
        
        # Generic Secrets
        (
            "generic_secret",
            SensitiveType.SECRET_KEY,
            r'(?i)(secret|api_key|apikey|token|password|passwd|pwd)[\'\"]?\s*[:=]\s*[\'\"]?[a-zA-Z0-9\-_]{8,}',
            "medium",
            "Generic Secret detected"
        ),
        (
            "generic_password",
            SensitiveType.PASSWORD,
            r'(?i)password[\'\"]?\s*[:=]\s*[\'\"]?[^\s\'\"]{4,}',
            "medium",
            "Password field detected"
        ),
    ]
    
    def __init__(self):
        """Initialize detector with compiled patterns"""
        self.compiled_patterns = []
        for name, stype, pattern, severity, desc in self.SENSITIVE_PATTERNS:
            try:
                compiled = re.compile(pattern)
                self.compiled_patterns.append((name, stype, compiled, severity, desc))
            except re.error:
                pass
    
    def detect(self, content: str) -> List[SensitiveMatch]:
        """
        Detect sensitive information in content
        
        Args:
            content: The clipboard content to scan
            
        Returns:
            List of SensitiveMatch objects
        """
        matches = []
        
        for pattern_name, stype, compiled, severity, desc in self.compiled_patterns:
            for match in compiled.finditer(content):
                value = match.group()
                value_preview = self._mask_value(value)
                
                sensitive_match = SensitiveMatch(
                    type=stype,
                    pattern_name=pattern_name,
                    value_preview=value_preview,
                    start_pos=match.start(),
                    end_pos=match.end(),
                    severity=severity,
                    description=desc
                )
                matches.append(sensitive_match)
        
        return matches
    
    def has_sensitive_data(self, content: str) -> bool:
        """Quick check if content contains sensitive data"""
        return len(self.detect(content)) > 0
    
    def get_highest_severity(self, matches: List[SensitiveMatch]) -> Optional[str]:
        """Get the highest severity level from matches"""
        if not matches:
            return None
        
        severity_order = {"critical": 4, "high": 3, "medium": 2, "low": 1}
        highest = "low"
        
        for match in matches:
            if severity_order.get(match.severity, 0) > severity_order.get(highest, 0):
                highest = match.severity
        
        return highest
    
    def _mask_value(self, value: str) -> str:
        """Mask sensitive value for display"""
        if len(value) <= 8:
            return "*" * len(value)
        
        return value[:4] + "*" * (len(value) - 8) + value[-4:]
    
    def get_severity_color(self, severity: str) -> str:
        """Get color for severity level"""
        colors = {
            "critical": "red",
            "high": "red",
            "medium": "yellow",
            "low": "blue",
        }
        return colors.get(severity, "white")
    
    def get_type_icon(self, stype: SensitiveType) -> str:
        """Get icon for sensitive type"""
        icons = {
            SensitiveType.API_KEY: "🔑",
            SensitiveType.PASSWORD: "🔐",
            SensitiveType.SECRET_KEY: "🗝️",
            SensitiveType.TOKEN: "🎫",
            SensitiveType.PRIVATE_KEY: "🔒",
            SensitiveType.CREDIT_CARD: "💳",
            SensitiveType.SSN: "🆔",
            SensitiveType.AWS_KEY: "☁️",
            SensitiveType.DATABASE_URL: "🗄️",
            SensitiveType.JWT: "🎫",
        }
        return icons.get(stype, "⚠️")
