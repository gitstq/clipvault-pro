"""
ClipVault Statistics Analyzer
Analyze clipboard usage patterns and statistics
"""

from collections import Counter
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from .database import ClipboardDatabase


class StatsAnalyzer:
    """Analyze clipboard usage statistics"""
    
    def __init__(self, db: ClipboardDatabase):
        """Initialize analyzer with database"""
        self.db = db
    
    def get_overview(self) -> Dict[str, Any]:
        """Get overall statistics overview"""
        stats = self.db.get_stats()
        
        # Add additional computed stats
        all_entries = self.db.get_all_entries(limit=10000)
        
        # Character count statistics
        char_counts = [e["char_count"] for e in all_entries]
        if char_counts:
            stats["avg_char_count"] = sum(char_counts) / len(char_counts)
            stats["max_char_count"] = max(char_counts)
            stats["min_char_count"] = min(char_counts)
            stats["total_chars"] = sum(char_counts)
        else:
            stats["avg_char_count"] = 0
            stats["max_char_count"] = 0
            stats["min_char_count"] = 0
            stats["total_chars"] = 0
        
        # Time-based stats
        stats["time_stats"] = self._get_time_stats(all_entries)
        
        # Top content types
        stats["top_types"] = self._get_top_types(all_entries)
        
        return stats
    
    def _get_time_stats(self, entries: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate time-based statistics"""
        if not entries:
            return {}
        
        now = datetime.now()
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        week_start = today_start - timedelta(days=today_start.weekday())
        month_start = today_start.replace(day=1)
        
        stats = {
            "today": 0,
            "this_week": 0,
            "this_month": 0,
            "older": 0,
            "hourly_distribution": Counter(),
            "daily_distribution": Counter(),
        }
        
        for entry in entries:
            try:
                created = datetime.fromisoformat(entry["created_at"].replace("Z", "+00:00"))
                created_naive = created.replace(tzinfo=None)
                
                if created_naive >= today_start:
                    stats["today"] += 1
                    stats["hourly_distribution"][created.hour] += 1
                
                if created_naive >= week_start:
                    stats["this_week"] += 1
                
                if created_naive >= month_start:
                    stats["this_month"] += 1
                
                if created_naive < month_start:
                    stats["older"] += 1
                
                # Daily distribution (last 30 days)
                day = created_naive.date().isoformat()
                stats["daily_distribution"][day] += 1
                
            except (ValueError, TypeError):
                pass
        
        # Convert Counter to dict for JSON serialization
        stats["hourly_distribution"] = dict(stats["hourly_distribution"])
        stats["daily_distribution"] = dict(stats["daily_distribution"])
        
        return stats
    
    def _get_top_types(self, entries: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Get top content types with counts"""
        type_counter = Counter(e["content_type"] for e in entries)
        
        top_types = []
        for content_type, count in type_counter.most_common(10):
            top_types.append({
                "type": content_type,
                "count": count,
                "percentage": round(count / len(entries) * 100, 1) if entries else 0
            })
        
        return top_types
    
    def get_usage_trend(self, days: int = 7) -> Dict[str, List]:
        """Get usage trend over specified days"""
        all_entries = self.db.get_all_entries(limit=10000)
        
        now = datetime.now()
        start_date = now - timedelta(days=days)
        
        daily_counts = Counter()
        daily_chars = Counter()
        
        for entry in all_entries:
            try:
                created = datetime.fromisoformat(entry["created_at"].replace("Z", "+00:00"))
                created_naive = created.replace(tzinfo=None)
                
                if created_naive >= start_date:
                    day = created_naive.date().isoformat()
                    daily_counts[day] += 1
                    daily_chars[day] += entry.get("char_count", 0)
                    
            except (ValueError, TypeError):
                pass
        
        # Generate complete date range
        dates = []
        counts = []
        chars = []
        
        for i in range(days):
            date = (now - timedelta(days=days - 1 - i)).date().isoformat()
            dates.append(date)
            counts.append(daily_counts.get(date, 0))
            chars.append(daily_chars.get(date, 0))
        
        return {
            "dates": dates,
            "counts": counts,
            "chars": chars
        }
    
    def get_hourly_pattern(self) -> Dict[int, int]:
        """Get usage pattern by hour of day"""
        all_entries = self.db.get_all_entries(limit=10000)
        
        hourly = Counter()
        for entry in all_entries:
            try:
                created = datetime.fromisoformat(entry["created_at"].replace("Z", "+00:00"))
                hourly[created.hour] += 1
            except (ValueError, TypeError):
                pass
        
        return dict(sorted(hourly.items()))
    
    def get_productivity_score(self) -> Dict[str, Any]:
        """Calculate productivity score based on usage patterns"""
        all_entries = self.db.get_all_entries(limit=1000)
        
        if not all_entries:
            return {"score": 0, "level": "No data"}
        
        # Calculate various metrics
        total_entries = len(all_entries)
        unique_entries = len(set(e["content_hash"] for e in all_entries))
        reuse_ratio = (total_entries - unique_entries) / total_entries if total_entries > 0 else 0
        
        # Code and command ratio
        code_count = sum(1 for e in all_entries if e["content_type"] == "code")
        command_count = sum(1 for e in all_entries if e["content_type"] == "command")
        productive_ratio = (code_count + command_count) / total_entries if total_entries > 0 else 0
        
        # Favorite usage
        favorite_count = sum(1 for e in all_entries if e["is_favorite"])
        favorite_ratio = favorite_count / total_entries if total_entries > 0 else 0
        
        # Calculate score (0-100)
        score = (
            reuse_ratio * 30 +  # Reusing content is efficient
            productive_ratio * 40 +  # Code/commands are productive
            favorite_ratio * 20 +  # Using favorites shows organization
            min(total_entries / 100, 1) * 10  # Activity level
        ) * 100
        
        score = min(100, max(0, score))
        
        # Determine level
        if score >= 80:
            level = "Excellent"
        elif score >= 60:
            level = "Good"
        elif score >= 40:
            level = "Average"
        elif score >= 20:
            level = "Needs Improvement"
        else:
            level = "Getting Started"
        
        return {
            "score": round(score, 1),
            "level": level,
            "reuse_ratio": round(reuse_ratio * 100, 1),
            "productive_ratio": round(productive_ratio * 100, 1),
            "favorite_ratio": round(favorite_ratio * 100, 1),
            "total_entries": total_entries,
        }
    
    def get_content_size_distribution(self) -> Dict[str, int]:
        """Get distribution of content sizes"""
        all_entries = self.db.get_all_entries(limit=10000)
        
        size_ranges = {
            "tiny (<50)": 0,      # < 50 chars
            "small (50-200)": 0,   # 50-200 chars
            "medium (200-500)": 0, # 200-500 chars
            "large (500-1000)": 0, # 500-1000 chars
            "huge (>1000)": 0,     # > 1000 chars
        }
        
        for entry in all_entries:
            char_count = entry.get("char_count", 0)
            if char_count < 50:
                size_ranges["tiny (<50)"] += 1
            elif char_count < 200:
                size_ranges["small (50-200)"] += 1
            elif char_count < 500:
                size_ranges["medium (200-500)"] += 1
            elif char_count < 1000:
                size_ranges["large (500-1000)"] += 1
            else:
                size_ranges["huge (>1000)"] += 1
        
        return size_ranges
    
    def generate_report(self) -> str:
        """Generate a text report of statistics"""
        stats = self.get_overview()
        productivity = self.get_productivity_score()
        size_dist = self.get_content_size_distribution()
        
        report = []
        report.append("=" * 50)
        report.append("📊 ClipVault Statistics Report")
        report.append("=" * 50)
        report.append("")
        
        # Overview
        report.append("📋 Overview")
        report.append("-" * 30)
        report.append(f"Total Entries: {stats['total_entries']}")
        report.append(f"Sensitive Items: {stats['sensitive_count']}")
        report.append(f"Favorites: {stats['favorite_count']}")
        report.append(f"Total Characters: {stats.get('total_chars', 0):,}")
        report.append(f"Average Size: {stats.get('avg_char_count', 0):.1f} chars")
        report.append("")
        
        # Productivity
        report.append("🎯 Productivity Score")
        report.append("-" * 30)
        report.append(f"Score: {productivity['score']}/100")
        report.append(f"Level: {productivity['level']}")
        report.append(f"Reuse Rate: {productivity['reuse_ratio']}%")
        report.append(f"Productive Content: {productivity['productive_ratio']}%")
        report.append("")
        
        # Content Types
        report.append("📁 Content Types")
        report.append("-" * 30)
        for type_info in stats.get("top_types", [])[:5]:
            report.append(f"  {type_info['type']}: {type_info['count']} ({type_info['percentage']}%)")
        report.append("")
        
        # Size Distribution
        report.append("📏 Size Distribution")
        report.append("-" * 30)
        for size_range, count in size_dist.items():
            report.append(f"  {size_range}: {count}")
        report.append("")
        
        # Time Stats
        time_stats = stats.get("time_stats", {})
        if time_stats:
            report.append("⏰ Time Statistics")
            report.append("-" * 30)
            report.append(f"Today: {time_stats.get('today', 0)}")
            report.append(f"This Week: {time_stats.get('this_week', 0)}")
            report.append(f"This Month: {time_stats.get('this_month', 0)}")
        
        report.append("")
        report.append("=" * 50)
        
        return "\n".join(report)
