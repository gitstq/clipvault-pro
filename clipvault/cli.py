#!/usr/bin/env python3
"""
ClipVault CLI - Command Line Interface
Lightweight Terminal Clipboard History Intelligent Manager
"""

import argparse
import sys
from pathlib import Path
from typing import Optional

from .config import Config, get_config
from .database import ClipboardDatabase
from .classifier import ContentClassifier
from .detector import SensitiveDetector
from .search import SearchEngine
from .stats import StatsAnalyzer
from .exporter import DataExporter
from .monitor import ClipboardMonitor
from .tui import TUIApp


def create_parser() -> argparse.ArgumentParser:
    """Create argument parser"""
    parser = argparse.ArgumentParser(
        prog="clipvault",
        description="📋 ClipVault - Lightweight Terminal Clipboard History Intelligent Manager",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  clipvault                    Launch interactive TUI
  clipvault list               List recent clipboard history
  clipvault search "keyword"   Search clipboard history
  clipvault copy 5             Copy entry #5 to clipboard
  clipvault monitor            Start clipboard monitoring
  clipvault stats              Show usage statistics
  clipvault export json        Export history to JSON
  clipvault clear --days 30    Clear entries older than 30 days
        """
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # List command
    list_parser = subparsers.add_parser("list", help="List clipboard history")
    list_parser.add_argument("-n", "--limit", type=int, default=20, help="Number of entries to show")
    list_parser.add_argument("-t", "--type", help="Filter by content type")
    list_parser.add_argument("-f", "--favorites", action="store_true", help="Show favorites only")
    list_parser.add_argument("-s", "--sensitive", action="store_true", help="Show sensitive only")
    
    # Search command
    search_parser = subparsers.add_parser("search", help="Search clipboard history")
    search_parser.add_argument("query", help="Search query")
    search_parser.add_argument("-m", "--mode", choices=["keyword", "regex", "fuzzy"], default="keyword", help="Search mode")
    search_parser.add_argument("-t", "--type", help="Filter by content type")
    search_parser.add_argument("-n", "--limit", type=int, default=20, help="Number of results")
    
    # Copy command
    copy_parser = subparsers.add_parser("copy", help="Copy entry to clipboard")
    copy_parser.add_argument("id", type=int, help="Entry ID to copy")
    
    # View command
    view_parser = subparsers.add_parser("view", help="View entry details")
    view_parser.add_argument("id", type=int, help="Entry ID to view")
    
    # Delete command
    delete_parser = subparsers.add_parser("delete", help="Delete entry")
    delete_parser.add_argument("id", type=int, help="Entry ID to delete")
    delete_parser.add_argument("-f", "--force", action="store_true", help="Force delete without confirmation")
    
    # Favorite command
    fav_parser = subparsers.add_parser("favorite", help="Toggle favorite status")
    fav_parser.add_argument("id", type=int, help="Entry ID")
    
    # Tag command
    tag_parser = subparsers.add_parser("tag", help="Manage tags for entry")
    tag_parser.add_argument("id", type=int, help="Entry ID")
    tag_parser.add_argument("tags", nargs="+", help="Tags to add")
    tag_parser.add_argument("-r", "--remove", action="store_true", help="Remove tags instead of adding")
    
    # Monitor command
    monitor_parser = subparsers.add_parser("monitor", help="Start clipboard monitoring")
    monitor_parser.add_argument("-d", "--daemon", action="store_true", help="Run as daemon")
    
    # Stats command
    stats_parser = subparsers.add_parser("stats", help="Show usage statistics")
    stats_parser.add_argument("-r", "--report", action="store_true", help="Generate full report")
    
    # Export command
    export_parser = subparsers.add_parser("export", help="Export clipboard history")
    export_parser.add_argument("format", choices=["json", "csv", "md"], help="Export format")
    export_parser.add_argument("-o", "--output", help="Output filename")
    export_parser.add_argument("-t", "--type", help="Filter by content type")
    export_parser.add_argument("-f", "--favorites", action="store_true", help="Export favorites only")
    export_parser.add_argument("--no-content", action="store_true", help="Exclude content from export")
    
    # Clear command
    clear_parser = subparsers.add_parser("clear", help="Clear clipboard history")
    clear_parser.add_argument("--days", type=int, help="Clear entries older than N days")
    clear_parser.add_argument("-f", "--force", action="store_true", help="Force clear without confirmation")
    
    # Config command
    config_parser = subparsers.add_parser("config", help="Manage configuration")
    config_parser.add_argument("action", choices=["show", "set", "reset"], help="Config action")
    config_parser.add_argument("key", nargs="?", help="Config key (dot notation)")
    config_parser.add_argument("value", nargs="?", help="Config value")
    
    # Detect command
    detect_parser = subparsers.add_parser("detect", help="Detect sensitive data in entry")
    detect_parser.add_argument("id", type=int, help="Entry ID to scan")
    
    return parser


def cmd_list(args, db: ClipboardDatabase) -> None:
    """List clipboard history"""
    entries = db.get_all_entries(
        limit=args.limit,
        content_type=args.type,
        favorites_only=args.favorites,
        sensitive_only=args.sensitive
    )
    
    if not entries:
        print("No entries found.")
        return
    
    classifier = ContentClassifier()
    
    print(f"\n📋 Clipboard History ({len(entries)} entries)\n")
    print(f"{'ID':<6} {'Type':<10} {'Preview':<50} {'Flags'}")
    print("-" * 80)
    
    for entry in entries:
        icon = classifier.get_type_icon(entry["content_type"])
        preview = entry["content"][:45].replace("\n", " ")
        flags = ""
        if entry["is_favorite"]:
            flags += "⭐"
        if entry["is_sensitive"]:
            flags += "🔒"
        
        print(f"{entry['id']:<6} {icon} {entry['content_type']:<8} {preview:<50} {flags}")
    
    print()


def cmd_search(args, db: ClipboardDatabase) -> None:
    """Search clipboard history"""
    engine = SearchEngine(db)
    results = engine.search(
        query=args.query,
        mode=args.mode,
        content_type=args.type,
        limit=args.limit
    )
    
    if not results:
        print(f"No results found for '{args.query}'")
        return
    
    classifier = ContentClassifier()
    
    print(f"\n🔍 Search Results for '{args.query}' ({len(results)} matches)\n")
    print(f"{'ID':<6} {'Type':<10} {'Preview':<50} {'Score'}")
    print("-" * 80)
    
    for entry in results:
        icon = classifier.get_type_icon(entry["content_type"])
        preview = entry["content"][:45].replace("\n", " ")
        score = entry.get("_score", 0)
        
        print(f"{entry['id']:<6} {icon} {entry['content_type']:<8} {preview:<50} {score:.2f}")
    
    print()


def cmd_copy(args, db: ClipboardDatabase) -> None:
    """Copy entry to clipboard"""
    entry = db.get_entry(args.id)
    
    if not entry:
        print(f"❌ Entry #{args.id} not found")
        return
    
    try:
        import pyperclip
        pyperclip.copy(entry["content"])
        print(f"✅ Copied entry #{args.id} to clipboard")
    except ImportError:
        print("❌ pyperclip not installed. Install with: pip install pyperclip")


def cmd_view(args, db: ClipboardDatabase) -> None:
    """View entry details"""
    entry = db.get_entry(args.id)
    
    if not entry:
        print(f"❌ Entry #{args.id} not found")
        return
    
    classifier = ContentClassifier()
    icon = classifier.get_type_icon(entry["content_type"])
    
    print(f"\n{'=' * 60}")
    print(f"📋 Entry #{entry['id']}")
    print(f"{'=' * 60}")
    print(f"Type:        {icon} {entry['content_type']}")
    print(f"Created:     {entry['created_at']}")
    print(f"Updated:     {entry['updated_at']}")
    print(f"Access:      {entry['access_count']} times")
    print(f"Characters:  {entry['char_count']}")
    
    if entry["is_favorite"]:
        print("Status:      ⭐ Favorite")
    if entry["is_sensitive"]:
        print("Warning:     🔒 Sensitive Data Detected!")
    if entry["tags"]:
        print(f"Tags:        {', '.join(entry['tags'])}")
    
    print(f"\n{'─' * 60}")
    print("Content:")
    print(f"{'─' * 60}")
    print(entry["content"])
    print(f"{'=' * 60}\n")


def cmd_delete(args, db: ClipboardDatabase) -> None:
    """Delete entry"""
    entry = db.get_entry(args.id)
    
    if not entry:
        print(f"❌ Entry #{args.id} not found")
        return
    
    if not args.force:
        confirm = input(f"Delete entry #{args.id}? [y/N] ").strip().lower()
        if confirm != "y":
            print("Cancelled.")
            return
    
    if db.delete_entry(args.id):
        print(f"🗑️ Entry #{args.id} deleted")
    else:
        print(f"❌ Failed to delete entry #{args.id}")


def cmd_favorite(args, db: ClipboardDatabase) -> None:
    """Toggle favorite status"""
    entry = db.get_entry(args.id)
    
    if not entry:
        print(f"❌ Entry #{args.id} not found")
        return
    
    new_status = not entry["is_favorite"]
    db.update_entry(args.id, is_favorite=new_status)
    
    status = "added to" if new_status else "removed from"
    print(f"{'⭐' if new_status else '☆'} Entry #{args.id} {status} favorites")


def cmd_tag(args, db: ClipboardDatabase) -> None:
    """Manage tags"""
    entry = db.get_entry(args.id)
    
    if not entry:
        print(f"❌ Entry #{args.id} not found")
        return
    
    current_tags = set(entry.get("tags", []))
    
    if args.remove:
        current_tags -= set(args.tags)
    else:
        current_tags |= set(args.tags)
    
    db.update_entry(args.id, tags=list(current_tags))
    print(f"🏷️ Tags updated: {', '.join(current_tags) if current_tags else 'none'}")


def cmd_monitor(args, db: ClipboardDatabase, config: Config) -> None:
    """Start clipboard monitoring"""
    print("📋 Starting clipboard monitor...")
    print("Press Ctrl+C to stop\n")
    
    def on_new_content(content: str, content_type: str) -> None:
        preview = content[:50].replace("\n", " ")
        print(f"✅ [{content_type}] {preview}")
    
    def on_sensitive(content: str, matches) -> None:
        print(f"⚠️ Sensitive data detected in: {content[:30]}...")
    
    monitor = ClipboardMonitor(
        db=db,
        config=config,
        on_new_content=on_new_content,
        on_sensitive_detected=on_sensitive
    )
    
    monitor.start()
    
    try:
        while monitor.is_running():
            import time
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\n⏹️ Stopping monitor...")
        monitor.stop()
        print("✅ Monitor stopped")


def cmd_stats(args, db: ClipboardDatabase) -> None:
    """Show statistics"""
    analyzer = StatsAnalyzer(db)
    
    if args.report:
        report = analyzer.generate_report()
        print(report)
    else:
        stats = analyzer.get_overview()
        
        print("\n📊 ClipVault Statistics\n")
        print(f"Total Entries:    {stats['total_entries']}")
        print(f"Favorites:        {stats['favorite_count']}")
        print(f"Sensitive:        {stats['sensitive_count']}")
        print(f"Total Characters: {stats.get('total_chars', 0):,}")
        print(f"Average Size:     {stats.get('avg_char_count', 0):.1f} chars")
        
        print("\n📁 Content Types:")
        for type_info in stats.get("top_types", [])[:5]:
            print(f"  {type_info['type']}: {type_info['count']} ({type_info['percentage']}%)")
        
        print()


def cmd_export(args, db: ClipboardDatabase, config: Config) -> None:
    """Export clipboard history"""
    exporter = DataExporter(db, config.export_dir)
    
    # Get entries to export
    if args.favorites:
        entries = db.get_all_entries(limit=10000, favorites_only=True)
    elif args.type:
        entries = db.get_all_entries(limit=10000, content_type=args.type)
    else:
        entries = None  # Export all
    
    # Export
    if args.format == "json":
        path = exporter.export_to_json(
            entries=entries,
            filename=args.output,
            include_content=not args.no_content
        )
    elif args.format == "csv":
        path = exporter.export_to_csv(
            entries=entries,
            filename=args.output,
            include_content=not args.no_content
        )
    else:  # md
        path = exporter.export_to_markdown(
            entries=entries,
            filename=args.output,
            include_content=not args.no_content
        )
    
    print(f"✅ Exported to: {path}")


def cmd_clear(args, db: ClipboardDatabase) -> None:
    """Clear clipboard history"""
    if not args.force:
        if args.days:
            confirm = input(f"Clear entries older than {args.days} days? [y/N] ").strip().lower()
        else:
            confirm = input("Clear ALL clipboard history? [y/N] ").strip().lower()
        
        if confirm != "y":
            print("Cancelled.")
            return
    
    count = db.clear_history(before_days=args.days)
    print(f"🗑️ Cleared {count} entries")


def cmd_config(args, config: Config) -> None:
    """Manage configuration"""
    if args.action == "show":
        import json
        print(json.dumps(config.config, indent=2))
    elif args.action == "set":
        if not args.key or args.value is None:
            print("Usage: clipvault config set <key> <value>")
            return
        config.set(args.key, args.value)
        config.save()
        print(f"✅ Set {args.key} = {args.value}")
    elif args.action == "reset":
        config.config = Config.DEFAULT_CONFIG.copy()
        config.save()
        print("✅ Configuration reset to defaults")


def cmd_detect(args, db: ClipboardDatabase) -> None:
    """Detect sensitive data"""
    entry = db.get_entry(args.id)
    
    if not entry:
        print(f"❌ Entry #{args.id} not found")
        return
    
    detector = SensitiveDetector()
    matches = detector.detect(entry["content"])
    
    if not matches:
        print("✅ No sensitive data detected")
        return
    
    print(f"\n⚠️ Sensitive Data Detected in Entry #{args.id}\n")
    print(f"{'Type':<15} {'Pattern':<20} {'Severity':<10} {'Preview'}")
    print("-" * 70)
    
    for match in matches:
        print(f"{match.type.value:<15} {match.pattern_name:<20} {match.severity:<10} {match.value_preview}")
    
    print()


def main() -> None:
    """Main entry point"""
    parser = create_parser()
    args = parser.parse_args()
    
    # Initialize config and database
    config = get_config()
    db = ClipboardDatabase(config.db_path)
    
    # Handle commands
    if args.command == "list":
        cmd_list(args, db)
    elif args.command == "search":
        cmd_search(args, db)
    elif args.command == "copy":
        cmd_copy(args, db)
    elif args.command == "view":
        cmd_view(args, db)
    elif args.command == "delete":
        cmd_delete(args, db)
    elif args.command == "favorite":
        cmd_favorite(args, db)
    elif args.command == "tag":
        cmd_tag(args, db)
    elif args.command == "monitor":
        cmd_monitor(args, db, config)
    elif args.command == "stats":
        cmd_stats(args, db)
    elif args.command == "export":
        cmd_export(args, db, config)
    elif args.command == "clear":
        cmd_clear(args, db)
    elif args.command == "config":
        cmd_config(args, config)
    elif args.command == "detect":
        cmd_detect(args, db)
    else:
        # No command - launch TUI
        try:
            app = TUIApp(db, config)
            app.run()
        except ImportError:
            print("For interactive TUI, install rich: pip install rich")
            print("Use 'clipvault --help' for available commands")


if __name__ == "__main__":
    main()
