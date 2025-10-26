"""
Schedule Manager Module
Handles parsing, validation, and checking of weekly schedules.
"""

import json
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from datetime import datetime, timedelta


class ScheduleManager:
    """Manages weekly schedule parsing and validation."""
    
    VALID_DAYS = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']
    
    def __init__(self, logger):
        """Initialize ScheduleManager with logger."""
        self.logger = logger
    
    def parse_schedule_string(self, schedule_str: str) -> Optional[Dict]:
        """
        Parse schedule from string format.
        
        Format: "mon:09:00-17:00;tue:10:00-14:00|15:00-18:00"
        Multiple ranges per day separated by |.
        
        Args:
            schedule_str: Schedule string
            
        Returns:
            Dict with schedule or None if invalid
        """
        try:
            schedule = {day: [] for day in self.VALID_DAYS}
            
            # Split by semicolon for different days
            day_parts = schedule_str.split(';')
            
            for part in day_parts:
                part = part.strip()
                if not part:
                    continue
                
                # Split day and times
                if ':' not in part:
                    self.logger.error(f"Invalid schedule format: {part}")
                    return None
                
                day_abbr, times = part.split(':', 1)
                day_abbr = day_abbr.strip().lower()
                
                # Convert abbreviation to full day name
                day_name = self._parse_day_name(day_abbr)
                if not day_name:
                    self.logger.error(f"Invalid day abbreviation: {day_abbr}")
                    return None
                
                # Split multiple time ranges by |
                time_ranges = [t.strip() for t in times.split('|')]
                
                for time_range in time_ranges:
                    if not self._validate_time_range(time_range):
                        self.logger.error(f"Invalid time range: {time_range}")
                        return None
                    schedule[day_name].append(time_range)
            
            return schedule
            
        except Exception as e:
            self.logger.error(f"Failed to parse schedule string: {e}")
            return None
    
    def parse_schedule_file(self, file_path: str) -> Optional[Dict]:
        """
        Parse schedule from JSON file.
        
        Args:
            file_path: Path to JSON schedule file
            
        Returns:
            Dict with schedule or None if invalid
        """
        try:
            path = Path(file_path)
            if not path.exists():
                self.logger.error(f"Schedule file not found: {file_path}")
                return None
            
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Normalize to full schedule
            schedule = {day: [] for day in self.VALID_DAYS}
            
            for day, times in data.items():
                day_name = self._parse_day_name(day.lower())
                if not day_name:
                    self.logger.error(f"Invalid day in schedule file: {day}")
                    return None
                
                if isinstance(times, str):
                    times = [times]
                
                for time_range in times:
                    if not self._validate_time_range(time_range):
                        self.logger.error(f"Invalid time range in schedule file: {time_range}")
                        return None
                    schedule[day_name].append(time_range)
            
            return schedule
            
        except json.JSONDecodeError as e:
            self.logger.error(f"Invalid JSON in schedule file: {e}")
            return None
        except Exception as e:
            self.logger.error(f"Failed to parse schedule file: {e}")
            return None
    
    def parse_set_week(self, time_range: str) -> Optional[Dict]:
        """
        Parse set-week format (applies same time to all days).
        
        Args:
            time_range: Time range to apply (e.g., "09:00-17:00")
            
        Returns:
            Dict with schedule or None if invalid
        """
        if not self._validate_time_range(time_range):
            self.logger.error(f"Invalid time range: {time_range}")
            return None
        
        # Apply to all days
        schedule = {day: [time_range] for day in self.VALID_DAYS}
        return schedule
    
    def validate_schedule(self, schedule: Dict) -> bool:
        """
        Validate a schedule dictionary.
        
        Args:
            schedule: Schedule dictionary
            
        Returns:
            True if valid, False otherwise
        """
        if not isinstance(schedule, dict):
            return False
        
        # Check all days are present
        for day in self.VALID_DAYS:
            if day not in schedule:
                return False
            
            # Validate time ranges
            if not isinstance(schedule[day], list):
                return False
            
            for time_range in schedule[day]:
                if not self._validate_time_range(time_range):
                    return False
        
        return True
    
    def check_access(self, schedule: Dict, day_name: str, current_time: str) -> Tuple[bool, str]:
        """
        Check if current time is within allowed schedule.
        
        Args:
            schedule: Schedule dictionary
            day_name: Current day name (e.g., "Monday")
            current_time: Current time string (e.g., "14:30")
            
        Returns:
            Tuple of (is_allowed, message)
        """
        day_name = day_name.lower()
        
        if day_name not in schedule:
            return False, f"Invalid day: {day_name}"
        
        time_ranges = schedule[day_name]
        
        if not time_ranges:
            return False, f"Access not allowed on {day_name.capitalize()}."
        
        # Parse current time
        try:
            current_hour, current_minute = map(int, current_time.split(':'))
            current_minutes = current_hour * 60 + current_minute
        except:
            return False, "Invalid current time format"
        
        # Check each time range
        for time_range in time_ranges:
            start_time, end_time = time_range.split('-')
            
            start_hour, start_minute = map(int, start_time.split(':'))
            end_hour, end_minute = map(int, end_time.split(':'))
            
            start_minutes = start_hour * 60 + start_minute
            end_minutes = end_hour * 60 + end_minute
            
            if start_minutes <= current_minutes < end_minutes:
                return True, "Access granted"
        
        # Find next allowed time
        next_range = time_ranges[0]  # Next range today or first range today
        for time_range in time_ranges:
            start_time, _ = time_range.split('-')
            start_hour, start_minute = map(int, start_time.split(':'))
            start_minutes = start_hour * 60 + start_minute
            
            if start_minutes > current_minutes:
                next_range = time_range
                break
        
        # Calculate remaining time
        start_time, end_time = next_range.split('-')
        start_hour, start_minute = map(int, start_time.split(':'))
        start_minutes = start_hour * 60 + start_minute
        
        if start_minutes > current_minutes:
            remaining = start_minutes - current_minutes
            hours = remaining // 60
            minutes = remaining % 60
            remaining_str = f"{hours:02d}:{minutes:02d}:00"
            
            allowed_ranges = ', '.join(time_ranges)
            message = f"Allowed time today: {allowed_ranges}\nRemaining time to unlock: {remaining_str}"
        else:
            # Next unlock is tomorrow or later
            allowed_ranges = ', '.join(time_ranges)
            message = f"No more access today. Next access: {allowed_ranges} tomorrow."
        
        return False, message
    
    def _parse_day_name(self, day_str: str) -> Optional[str]:
        """Parse day name from various formats."""
        day_str = day_str.lower().strip()
        
        # Full name
        if day_str in self.VALID_DAYS:
            return day_str
        
        # Abbreviations
        abbr_map = {
            'mon': 'monday',
            'tue': 'tuesday',
            'wed': 'wednesday',
            'thu': 'thursday',
            'fri': 'friday',
            'sat': 'saturday',
            'sun': 'sunday'
        }
        
        return abbr_map.get(day_str)
    
    def _validate_time_range(self, time_range: str) -> bool:
        """Validate a time range string (e.g., "09:00-17:00")."""
        try:
            if '-' not in time_range:
                return False
            
            start, end = time_range.split('-')
            
            # Validate start time
            start_parts = start.strip().split(':')
            if len(start_parts) != 2:
                return False
            start_hour, start_minute = map(int, start_parts)
            if not (0 <= start_hour < 24 and 0 <= start_minute < 60):
                return False
            
            # Validate end time
            end_parts = end.strip().split(':')
            if len(end_parts) != 2:
                return False
            end_hour, end_minute = map(int, end_parts)
            if not (0 <= end_hour < 24 and 0 <= end_minute < 60):
                return False
            
            # Ensure start < end
            start_minutes = start_hour * 60 + start_minute
            end_minutes = end_hour * 60 + end_minute
            if start_minutes >= end_minutes:
                return False
            
            return True
            
        except:
            return False
