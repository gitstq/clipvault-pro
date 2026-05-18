"""
ClipVault Data Exporter
Export clipboard history to various formats
"""

import csv
import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from .database import ClipboardDatabase


class DataExporter:
    """Export clipboard history to various formats"""
    
    def __init__(self, db: ClipboardDatabase, export_dir: Path):
        """Initialize exporter"""
        self.db = db
        self.export_dir = export_dir
        self.export_dir.mkdir(parents=True, exist_ok=True)
    
    def export_to_json(
        self,
        entries: Optional[List[Dict[str, Any]]] = None,
        filename: Optional[str] = None,
        include_content: bool = True,
        pretty: bool = True
    ) -> Path:
        """
        Export history to JSON file
        
        Args:
            entries: Entries to export (None = all)
            filename: Output filename (None = auto-generated)
            include_content: Include full content
            pretty: Pretty print JSON
            
        Returns:
            Path to exported file
        """
        if entries is None:
            entries = self.db.get_all_entries(limit=10000)
        
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"clipvault_export_{timestamp}.json"
        
        export_path = self.export_dir / filename
        
        # Prepare export data
        export_data = {
            "export_info": {
                "version": "1.0.0",
                "exported_at": datetime.now().isoformat(),
                "total_entries": len(entries),
            },
            "entries": []
        }
        
        for entry in entries:
            export_entry = {
                "id": entry["id"],
                "content_type": entry["content_type"],
                "is_sensitive": entry["is_sensitive"],
                "is_favorite": entry["is_favorite"],
                "tags": entry["tags"],
                "char_count": entry["char_count"],
                "created_at": entry["created_at"],
                "access_count": entry["access_count"],
            }
            
            if include_content:
                export_entry["content"] = entry["content"]
            
            export_data["entries"].append(export_entry)
        
        # Write to file
        with open(export_path, "w", encoding="utf-8") as f:
            if pretty:
                json.dump(export_data, f, indent=2, ensure_ascii=False)
            else:
                json.dump(export_data, f, ensure_ascii=False)
        
        return export_path
    
    def export_to_csv(
        self,
        entries: Optional[List[Dict[str, Any]]] = None,
        filename: Optional[str] = None,
        include_content: bool = True
    ) -> Path:
        """
        Export history to CSV file
        
        Args:
            entries: Entries to export (None = all)
            filename: Output filename (None = auto-generated)
            include_content: Include full content
            
        Returns:
            Path to exported file
        """
        if entries is None:
            entries = self.db.get_all_entries(limit=10000)
        
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"clipvault_export_{timestamp}.csv"
        
        export_path = self.export_dir / filename
        
        # Define columns
        fieldnames = [
            "id",
            "content_type",
            "is_sensitive",
            "is_favorite",
            "tags",
            "char_count",
            "created_at",
            "access_count",
        ]
        
        if include_content:
            fieldnames.insert(1, "content")
        
        # Write to file
        with open(export_path, "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            
            for entry in entries:
                row = {
                    "id": entry["id"],
                    "content_type": entry["content_type"],
                    "is_sensitive": int(entry["is_sensitive"]),
                    "is_favorite": int(entry["is_favorite"]),
                    "tags": ",".join(entry["tags"]),
                    "char_count": entry["char_count"],
                    "created_at": entry["created_at"],
                    "access_count": entry["access_count"],
                }
                
                if include_content:
                    row["content"] = entry["content"]
                
                writer.writerow(row)
        
        return export_path
    
    def export_to_markdown(
        self,
        entries: Optional[List[Dict[str, Any]]] = None,
        filename: Optional[str] = None,
        include_content: bool = True
    ) -> Path:
        """
        Export history to Markdown file
        
        Args:
            entries: Entries to export (None = all)
            filename: Output filename (None = auto-generated)
            include_content: Include full content
            
        Returns:
            Path to exported file
        """
        if entries is None:
            entries = self.db.get_all_entries(limit=1000)
        
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"clipvault_export_{timestamp}.md"
        
        export_path = self.export_dir / filename
        
        lines = []
        lines.append("# ClipVault Export")
        lines.append("")
        lines.append(f"**Exported at:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append(f"**Total entries:** {len(entries)}")
        lines.append("")
        lines.append("---")
        lines.append("")
        
        for i, entry in enumerate(entries, 1):
            lines.append(f"## Entry {i}")
            lines.append("")
            lines.append(f"- **Type:** {entry['content_type']}")
            lines.append(f"- **Created:** {entry['created_at']}")
            lines.append(f"- **Access Count:** {entry['access_count']}")
            
            if entry["is_sensitive"]:
                lines.append("- **⚠️ Sensitive Data Detected**")
            
            if entry["is_favorite"]:
                lines.append("- **⭐ Favorite**")
            
            if entry["tags"]:
                lines.append(f"- **Tags:** {', '.join(entry['tags'])}")
            
            lines.append("")
            
            if include_content:
                lines.append("### Content")
                lines.append("")
                lines.append("```")
                lines.append(entry["content"])
                lines.append("```")
                lines.append("")
            
            lines.append("---")
            lines.append("")
        
        with open(export_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        
        return export_path
    
    def export_by_type(
        self,
        content_type: str,
        format: str = "json"
    ) -> Optional[Path]:
        """
        Export entries of specific type
        
        Args:
            content_type: Content type to filter
            format: Export format (json, csv, md)
            
        Returns:
            Path to exported file or None if no entries
        """
        entries = self.db.get_all_entries(limit=10000, content_type=content_type)
        
        if not entries:
            return None
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        ext = {"json": "json", "csv": "csv", "md": "md"}.get(format, "json")
        filename = f"clipvault_{content_type}_{timestamp}.{ext}"
        
        if format == "json":
            return self.export_to_json(entries, filename)
        elif format == "csv":
            return self.export_to_csv(entries, filename)
        elif format == "md":
            return self.export_to_markdown(entries, filename)
        
        return None
    
    def export_favorites(self, format: str = "json") -> Optional[Path]:
        """Export favorite entries"""
        entries = self.db.get_all_entries(limit=10000, favorites_only=True)
        
        if not entries:
            return None
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        ext = {"json": "json", "csv": "csv", "md": "md"}.get(format, "json")
        filename = f"clipvault_favorites_{timestamp}.{ext}"
        
        if format == "json":
            return self.export_to_json(entries, filename)
        elif format == "csv":
            return self.export_to_csv(entries, filename)
        elif format == "md":
            return self.export_to_markdown(entries, filename)
        
        return None
    
    def get_export_history(self) -> List[Path]:
        """Get list of exported files"""
        return list(self.export_dir.glob("clipvault_*"))
    
    def cleanup_old_exports(self, days: int = 30) -> int:
        """Remove exports older than specified days"""
        import time
        
        cutoff = time.time() - (days * 86400)
        removed = 0
        
        for export_file in self.export_dir.glob("clipvault_*"):
            if export_file.stat().st_mtime < cutoff:
                export_file.unlink()
                removed += 1
        
        return removed
