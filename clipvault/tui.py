"""
ClipVault TUI (Terminal User Interface)
Beautiful terminal interface for clipboard management
"""

import sys
from typing import Any, Dict, List, Optional

from .classifier import ContentClassifier
from .config import Config
from .database import ClipboardDatabase
from .detector import SensitiveDetector
from .search import SearchEngine
from .stats import StatsAnalyzer


class TUIApp:
    """Terminal User Interface for ClipVault"""
    
    def __init__(self, db: ClipboardDatabase, config: Config):
        """Initialize TUI application"""
        self.db = db
        self.config = config
        self.classifier = ContentClassifier()
        self.detector = SensitiveDetector()
        self.search_engine = SearchEngine(db)
        self.stats_analyzer = StatsAnalyzer(db)
        
        self.entries: List[Dict[str, Any]] = []
        self.current_page = 0
        self.selected_index = 0
        self.mode = "list"  # list, search, detail, stats
        self.search_query = ""
        self.filter_type: Optional[str] = None
        self.show_favorites_only = False
        self.show_sensitive_only = False
        self.message = ""
        self.running = True
    
    def run(self) -> None:
        """Run the TUI application"""
        try:
            # Try to use rich for beautiful TUI
            self._run_with_rich()
        except ImportError:
            # Fallback to simple TUI
            self._run_simple()
    
    def _run_with_rich(self) -> None:
        """Run TUI with rich library"""
        from rich.console import Console
        from rich.panel import Panel
        from rich.table import Table
        from rich.text import Text
        from rich.layout import Layout
        from rich.live import Live
        from rich.prompt import Prompt
        from rich import box
        
        console = Console()
        
        while self.running:
            # Refresh entries
            self._refresh_entries()
            
            # Build layout
            layout = Layout()
            
            # Header
            header_text = Text()
            header_text.append("📋 ClipVault ", style="bold cyan")
            header_text.append(f"[{self.mode.upper()}]", style="bold yellow")
            
            if self.filter_type:
                header_text.append(f" [Filter: {self.filter_type}]", style="green")
            if self.show_favorites_only:
                header_text.append(" [⭐ Favorites]", style="yellow")
            if self.show_sensitive_only:
                header_text.append(" [🔒 Sensitive]", style="red")
            
            # Stats bar
            stats = self.db.get_stats()
            stats_text = Text()
            stats_text.append(f"Total: {stats['total_entries']} | ", style="dim")
            stats_text.append(f"Favorites: {stats['favorite_count']} | ", style="yellow")
            stats_text.append(f"Sensitive: {stats['sensitive_count']}", style="red")
            
            # Content table
            table = Table(
                box=box.ROUNDED,
                show_header=True,
                header_style="bold cyan",
                expand=True
            )
            
            table.add_column("#", style="dim", width=4)
            table.add_column("Type", width=8)
            table.add_column("Preview", overflow="ellipsis")
            table.add_column("Size", width=6)
            table.add_column("Date", width=10)
            table.add_column("", width=3)
            
            page_size = self.config.page_size
            start_idx = self.current_page * page_size
            page_entries = self.entries[start_idx:start_idx + page_size]
            
            for i, entry in enumerate(page_entries):
                is_selected = i == self.selected_index
                style = "bold" if is_selected else ""
                
                # Type with icon
                type_icon = self.classifier.get_type_icon(entry["content_type"])
                type_str = f"{type_icon} {entry['content_type'][:6]}"
                
                # Preview
                preview = entry["content"][:60].replace("\n", " ")
                if is_selected:
                    preview = f"► {preview}"
                
                # Size
                size = self._format_size(entry["char_count"])
                
                # Date
                date = entry["created_at"][:10] if entry["created_at"] else ""
                
                # Flags
                flags = ""
                if entry["is_favorite"]:
                    flags += "⭐"
                if entry["is_sensitive"]:
                    flags += "🔒"
                
                table.add_row(
                    str(start_idx + i + 1),
                    Text(type_str, style=style),
                    Text(preview, style=style),
                    size,
                    date,
                    flags
                )
            
            # Help bar
            help_text = Text()
            help_text.append("j/k: Navigate | ", style="dim")
            help_text.append("Enter: View | ", style="dim")
            help_text.append("/: Search | ", style="dim")
            help_text.append("c: Copy | ", style="dim")
            help_text.append("f: Favorite | ", style="dim")
            help_text.append("d: Delete | ", style="dim")
            help_text.append("t: Type Filter | ", style="dim")
            help_text.append("s: Stats | ", style="dim")
            help_text.append("q: Quit", style="dim")
            
            # Build panel
            content = Table.grid(padding=1)
            content.add_row(header_text)
            content.add_row(stats_text)
            content.add_row(table)
            content.add_row(help_text)
            
            if self.message:
                content.add_row(Text(self.message, style="bold green"))
            
            panel = Panel(content, title="ClipVault", border_style="cyan")
            
            # Render
            console.clear()
            console.print(panel)
            
            # Handle input
            try:
                key = console.input()
                self._handle_input(key)
            except (EOFError, KeyboardInterrupt):
                self.running = False
    
    def _run_simple(self) -> None:
        """Run simple TUI without rich library"""
        print("\n📋 ClipVault - Clipboard History Manager")
        print("=" * 50)
        
        while self.running:
            self._refresh_entries()
            
            # Display entries
            print(f"\nPage {self.current_page + 1} | Mode: {self.mode}")
            print("-" * 50)
            
            page_size = 10
            start_idx = self.current_page * page_size
            page_entries = self.entries[start_idx:start_idx + page_size]
            
            for i, entry in enumerate(page_entries):
                marker = "►" if i == self.selected_index else " "
                preview = entry["content"][:40].replace("\n", " ")
                flags = ""
                if entry["is_favorite"]:
                    flags += "⭐"
                if entry["is_sensitive"]:
                    flags += "🔒"
                
                print(f"{marker} {start_idx + i + 1}. [{entry['content_type']}] {preview} {flags}")
            
            print("-" * 50)
            print("Commands: n(ext) p(rev) v(iew) c(opy) f(avorite) d(elete) s(earch) q(uit)")
            
            try:
                cmd = input("> ").strip().lower()
                self._handle_simple_command(cmd)
            except (EOFError, KeyboardInterrupt):
                self.running = False
    
    def _refresh_entries(self) -> None:
        """Refresh entries from database"""
        if self.mode == "search" and self.search_query:
            self.entries = self.search_engine.search(self.search_query, limit=100)
        elif self.show_favorites_only:
            self.entries = self.db.get_all_entries(limit=100, favorites_only=True)
        elif self.show_sensitive_only:
            self.entries = self.db.get_all_entries(limit=100, sensitive_only=True)
        elif self.filter_type:
            self.entries = self.db.get_all_entries(limit=100, content_type=self.filter_type)
        else:
            self.entries = self.db.get_all_entries(limit=100)
    
    def _handle_input(self, key: str) -> None:
        """Handle keyboard input"""
        key = key.lower()
        
        if key == "q":
            self.running = False
        elif key == "j":
            self._move_selection(1)
        elif key == "k":
            self._move_selection(-1)
        elif key == "n":
            self._next_page()
        elif key == "p":
            self._prev_page()
        elif key == "enter":
            self._view_detail()
        elif key == "/":
            self._start_search()
        elif key == "c":
            self._copy_selected()
        elif key == "f":
            self._toggle_favorite()
        elif key == "d":
            self._delete_selected()
        elif key == "t":
            self._filter_by_type()
        elif key == "s":
            self._show_stats()
        elif key == "r":
            self._refresh_entries()
        elif key == "escape":
            self._reset_filters()
    
    def _handle_simple_command(self, cmd: str) -> None:
        """Handle simple command input"""
        if cmd == "q":
            self.running = False
        elif cmd == "n":
            self._next_page()
        elif cmd == "p":
            self._prev_page()
        elif cmd == "v":
            self._view_detail()
        elif cmd == "c":
            self._copy_selected()
        elif cmd == "f":
            self._toggle_favorite()
        elif cmd == "d":
            self._delete_selected()
        elif cmd == "s":
            self._start_search()
        elif cmd.isdigit():
            idx = int(cmd) - 1
            if 0 <= idx < len(self.entries):
                self.selected_index = idx
    
    def _move_selection(self, delta: int) -> None:
        """Move selection up or down"""
        page_size = self.config.page_size
        new_index = self.selected_index + delta
        
        if 0 <= new_index < min(page_size, len(self.entries) - self.current_page * page_size):
            self.selected_index = new_index
    
    def _next_page(self) -> None:
        """Go to next page"""
        page_size = self.config.page_size
        max_pages = (len(self.entries) + page_size - 1) // page_size
        if self.current_page < max_pages - 1:
            self.current_page += 1
            self.selected_index = 0
    
    def _prev_page(self) -> None:
        """Go to previous page"""
        if self.current_page > 0:
            self.current_page -= 1
            self.selected_index = 0
    
    def _get_selected_entry(self) -> Optional[Dict[str, Any]]:
        """Get currently selected entry"""
        page_size = self.config.page_size
        start_idx = self.current_page * page_size
        actual_idx = start_idx + self.selected_index
        
        if 0 <= actual_idx < len(self.entries):
            return self.entries[actual_idx]
        return None
    
    def _view_detail(self) -> None:
        """View entry details"""
        entry = self._get_selected_entry()
        if entry:
            print("\n" + "=" * 60)
            print(f"📋 Entry #{entry['id']}")
            print(f"Type: {entry['content_type']}")
            print(f"Created: {entry['created_at']}")
            print(f"Access Count: {entry['access_count']}")
            if entry['is_favorite']:
                print("⭐ Favorite")
            if entry['is_sensitive']:
                print("🔒 Sensitive Data Detected!")
            print("-" * 60)
            print(entry['content'])
            print("=" * 60)
            input("Press Enter to continue...")
    
    def _copy_selected(self) -> None:
        """Copy selected entry to clipboard"""
        entry = self._get_selected_entry()
        if entry:
            try:
                import pyperclip
                pyperclip.copy(entry["content"])
                self.message = "✅ Copied to clipboard!"
            except ImportError:
                self.message = "❌ pyperclip not installed"
    
    def _toggle_favorite(self) -> None:
        """Toggle favorite status of selected entry"""
        entry = self._get_selected_entry()
        if entry:
            new_status = not entry["is_favorite"]
            self.db.update_entry(entry["id"], is_favorite=new_status)
            self.message = f"{'⭐ Added to' if new_status else 'Removed from'} favorites"
    
    def _delete_selected(self) -> None:
        """Delete selected entry"""
        entry = self._get_selected_entry()
        if entry:
            self.db.delete_entry(entry["id"])
            self.message = "🗑️ Entry deleted"
            self._refresh_entries()
    
    def _start_search(self) -> None:
        """Start search mode"""
        try:
            query = input("Search: ").strip()
            if query:
                self.search_query = query
                self.mode = "search"
                self.current_page = 0
                self.selected_index = 0
        except EOFError:
            pass
    
    def _filter_by_type(self) -> None:
        """Filter by content type"""
        print("\nFilter by type:")
        print("1. url  2. code  3. email  4. json  5. command  6. Clear filter")
        
        try:
            choice = input("Choice: ").strip()
            type_map = {
                "1": "url", "2": "code", "3": "email", "4": "json", "5": "command"
            }
            if choice in type_map:
                self.filter_type = type_map[choice]
            elif choice == "6":
                self.filter_type = None
            
            self.current_page = 0
            self.selected_index = 0
        except EOFError:
            pass
    
    def _show_stats(self) -> None:
        """Show statistics"""
        report = self.stats_analyzer.generate_report()
        print("\n" + report)
        input("\nPress Enter to continue...")
    
    def _reset_filters(self) -> None:
        """Reset all filters"""
        self.filter_type = None
        self.show_favorites_only = False
        self.show_sensitive_only = False
        self.search_query = ""
        self.mode = "list"
        self.current_page = 0
        self.selected_index = 0
    
    def _format_size(self, char_count: int) -> str:
        """Format character count for display"""
        if char_count < 1000:
            return f"{char_count}"
        elif char_count < 1000000:
            return f"{char_count / 1000:.1f}K"
        else:
            return f"{char_count / 1000000:.1f}M"
