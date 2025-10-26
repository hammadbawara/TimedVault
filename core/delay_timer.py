"""
Delay Timer Module
Handles countdown timer for delayed file access.
"""

import time
import sys
from typing import Optional


class DelayTimer:
    """Manages countdown timer for delayed access."""
    
    def __init__(self, logger):
        """Initialize DelayTimer with logger."""
        self.logger = logger
    
    def countdown(self, delay_str: str) -> bool:
        """
        Display countdown timer for the specified delay.
        
        Args:
            delay_str: Delay string (e.g., "10s", "5m", "2h")
            
        Returns:
            True if countdown completed, False if cancelled
        """
        seconds = self._parse_delay(delay_str)
        
        if seconds is None:
            self.logger.error(f"ERROR: Invalid delay format. Use 10s/10m/2h.")
            return False
        
        if seconds == 0:
            return True
        
        try:
            # Display countdown
            remaining = seconds
            
            while remaining > 0:
                # Format time
                hours = remaining // 3600
                minutes = (remaining % 3600) // 60
                secs = remaining % 60
                
                # Display countdown
                if hours > 0:
                    time_str = f"{hours:02d}:{minutes:02d}:{secs:02d}"
                else:
                    time_str = f"{minutes:02d}:{secs:02d}"
                
                # Print with carriage return to overwrite
                sys.stdout.write(f"\r⏳ Unlocking in: {time_str} (Press Ctrl+C to cancel)")
                sys.stdout.flush()
                
                time.sleep(1)
                remaining -= 1
            
            # Clear line and show completion
            sys.stdout.write("\r" + " " * 60 + "\r")
            sys.stdout.flush()
            print("✓ Countdown complete!\n")
            
            return True
            
        except KeyboardInterrupt:
            # User cancelled
            sys.stdout.write("\r" + " " * 60 + "\r")
            sys.stdout.flush()
            print("\n✗ Countdown cancelled by user.\n")
            return False
        except Exception as e:
            self.logger.error(f"Error during countdown: {e}")
            return False
    
    def _parse_delay(self, delay_str: str) -> Optional[int]:
        """
        Parse delay string to seconds.
        
        Args:
            delay_str: Delay string (e.g., "10s", "5m", "2h")
            
        Returns:
            Number of seconds or None if invalid
        """
        try:
            delay_str = delay_str.strip().lower()
            
            # Extract number and unit
            if delay_str.endswith('s'):
                return int(delay_str[:-1])
            elif delay_str.endswith('m'):
                return int(delay_str[:-1]) * 60
            elif delay_str.endswith('h'):
                return int(delay_str[:-1]) * 3600
            else:
                # Try parsing as plain seconds
                return int(delay_str)
                
        except (ValueError, IndexError):
            return None
