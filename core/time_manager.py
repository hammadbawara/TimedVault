"""
Time Manager Module
Handles fetching and parsing time from external APIs.
"""

import requests
from typing import Optional, Dict


class TimeManager:
    """Manages time verification from external APIs."""
    
    PRIMARY_API = "https://timeapi.io/api/time/current/zone?timeZone=Asia%2FKarachi"
    BACKUP_API = "https://worldtimeapi.org/api/timezone/Asia/Karachi"
    TIMEOUT = 10  # seconds
    
    def __init__(self, logger):
        """Initialize TimeManager with logger."""
        self.logger = logger
    
    def get_current_time(self) -> Optional[Dict]:
        """
        Fetch current time from external API.
        
        Returns:
            Dict with time information or None if offline.
        """
        # Try primary API
        time_data = self._fetch_primary_api()
        if time_data:
            return time_data
        
        self.logger.verbose("Primary API failed, trying backup...")
        
        # Try backup API
        time_data = self._fetch_backup_api()
        if time_data:
            return time_data
        
        self.logger.verbose("Both APIs failed.")
        return None
    
    def _fetch_primary_api(self) -> Optional[Dict]:
        """Fetch time from primary API (timeapi.io)."""
        try:
            self.logger.verbose(f"Fetching time from primary API: {self.PRIMARY_API}")
            response = requests.get(self.PRIMARY_API, timeout=self.TIMEOUT)
            response.raise_for_status()
            
            data = response.json()
            
            # Validate required fields
            required_fields = ['year', 'month', 'day', 'hour', 'minute', 'seconds', 'dayOfWeek']
            if all(field in data for field in required_fields):
                self.logger.verbose(f"✓ Time verified: {data['dayOfWeek']}, {data['hour']:02d}:{data['minute']:02d}")
                return data
            else:
                self.logger.verbose("Invalid response format from primary API")
                return None
                
        except requests.exceptions.Timeout:
            self.logger.verbose("Primary API timeout")
            return None
        except requests.exceptions.RequestException as e:
            self.logger.verbose(f"Primary API error: {e}")
            return None
        except Exception as e:
            self.logger.verbose(f"Unexpected error with primary API: {e}")
            return None
    
    def _fetch_backup_api(self) -> Optional[Dict]:
        """Fetch time from backup API (worldtimeapi.org)."""
        try:
            self.logger.verbose(f"Fetching time from backup API: {self.BACKUP_API}")
            response = requests.get(self.BACKUP_API, timeout=self.TIMEOUT)
            response.raise_for_status()
            
            data = response.json()
            
            # Parse datetime string
            # Format: 2025-10-26T11:34:54.826981+05:00
            if 'datetime' in data:
                datetime_str = data['datetime']
                # Parse ISO format
                import datetime as dt
                parsed_time = dt.datetime.fromisoformat(datetime_str.replace('Z', '+00:00'))
                
                # Map day_of_week (0=Monday) to day name
                day_names = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
                day_of_week = data.get('day_of_week', parsed_time.weekday())
                
                result = {
                    'year': parsed_time.year,
                    'month': parsed_time.month,
                    'day': parsed_time.day,
                    'hour': parsed_time.hour,
                    'minute': parsed_time.minute,
                    'seconds': parsed_time.second,
                    'dayOfWeek': day_names[day_of_week],
                    'dateTime': datetime_str,
                    'timeZone': data.get('timezone', 'Asia/Karachi')
                }
                
                self.logger.verbose(f"✓ Time verified: {result['dayOfWeek']}, {result['hour']:02d}:{result['minute']:02d}")
                return result
            else:
                self.logger.verbose("Invalid response format from backup API")
                return None
                
        except requests.exceptions.Timeout:
            self.logger.verbose("Backup API timeout")
            return None
        except requests.exceptions.RequestException as e:
            self.logger.verbose(f"Backup API error: {e}")
            return None
        except Exception as e:
            self.logger.verbose(f"Unexpected error with backup API: {e}")
            return None
