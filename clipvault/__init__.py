"""
ClipVault - Lightweight Terminal Clipboard History Intelligent Manager
轻量级终端剪贴板历史智能管理引擎

A zero-dependency clipboard history manager with intelligent classification,
semantic search, sensitive data detection, and beautiful TUI interface.
"""

__version__ = "1.0.0"
__author__ = "ClipVault Team"
__license__ = "MIT"

from .cli import main
from .database import ClipboardDatabase
from .classifier import ContentClassifier
from .detector import SensitiveDetector
from .search import SearchEngine
from .stats import StatsAnalyzer

__all__ = [
    "main",
    "ClipboardDatabase",
    "ContentClassifier",
    "SensitiveDetector",
    "SearchEngine",
    "StatsAnalyzer",
]
