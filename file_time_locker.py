#!/usr/bin/env python3
"""
TimedVault - File Time Locker
A secure file encryption system with time-based access control.
"""

import sys
import argparse
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from core.time_manager import TimeManager
from core.schedule_manager import ScheduleManager
from core.file_locker import FileLocker
from core.delay_timer import DelayTimer
from core.exe_builder import ExeBuilder
from utils.logger import Logger

# MASTER KEY - Will be replaced during build
MASTER_KEY = b"<PLACEHOLDER_KEY_WILL_BE_GENERATED_AT_BUILD_TIME>"

VERSION = "1.0.0"


class TimedVault:
    """Main application class for File Time Locker."""
    
    def __init__(self, master_key: bytes, verbose: bool = False):
        """Initialize the application with master key."""
        self.logger = Logger(verbose=verbose)
        self.time_manager = TimeManager(self.logger)
        self.schedule_manager = ScheduleManager(self.logger)
        self.file_locker = FileLocker(master_key, self.logger)
        self.delay_timer = DelayTimer(self.logger)
        
    def lock_file(self, args):
        """Lock a file with the specified schedule."""
        try:
            # Read the input file
            file_path = Path(args.lock)
            if not file_path.exists():
                self.logger.error(f"ERROR: File not found: {file_path}")
                return 1
                
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Determine title
            title = args.title if args.title else file_path.stem
            
            # Parse schedule
            schedule = self._parse_schedule(args)
            if not schedule:
                return 1
            
            # Validate schedule
            if not self.schedule_manager.validate_schedule(schedule):
                self.logger.error("ERROR: Invalid schedule format.")
                return 1
            
            # Prepare metadata
            from datetime import datetime, timezone
            metadata = {
                "title": title,
                "locked_at": datetime.now(timezone.utc).isoformat(),
                "schedule": schedule,
                "delay": args.delay if args.delay else None,
                "notes": args.notes if hasattr(args, 'notes') and args.notes else None
            }
            
            # Check if file already exists
            output_path = Path("lockedfiles") / f"{title}.enc"
            if output_path.exists() and not args.overwrite:
                self.logger.error(f"ERROR: Locked file '{title}.enc' already exists. Use --overwrite to replace.")
                return 1
            
            # Encrypt and save
            success = self.file_locker.lock_file(title, content, metadata, args.overwrite)
            if success:
                self.logger.info(f"✓ File '{title}' locked successfully!")
                self.logger.info(f"  Location: {output_path}")
                return 0
            else:
                return 1
                
        except Exception as e:
            self.logger.error(f"ERROR: Failed to lock file: {e}")
            return 1
    
    def view_file(self, args):
        """View/unlock a locked file if time permits."""
        try:
            title = args.view
            
            # Get current time from external API
            self.logger.info("Verifying current time from external source...")
            current_time = self.time_manager.get_current_time()
            
            if not current_time:
                self.logger.error("Error: Cannot verify external time — unlocking disabled offline.")
                return 1
            
            # Decrypt the file
            result = self.file_locker.unlock_file(title)
            if not result:
                return 1
            
            metadata, content = result
            
            # Check if current time is in allowed window
            day_name = current_time['dayOfWeek'].lower()
            hour = current_time['hour']
            minute = current_time['minute']
            current_time_str = f"{hour:02d}:{minute:02d}"
            
            is_allowed, message = self.schedule_manager.check_access(
                metadata['schedule'], 
                day_name, 
                current_time_str
            )
            
            if is_allowed:
                # Handle delay if set
                if metadata.get('delay'):
                    self.logger.info(f"Delay timer set: {metadata['delay']}")
                    self.logger.info("Starting countdown...")
                    
                    if not self.delay_timer.countdown(metadata['delay']):
                        self.logger.info("Countdown cancelled.")
                        return 1
                
                # Display the content
                self._display_content(metadata, content)
                return 0
            else:
                # Display lock information
                self._display_lock_info(metadata, day_name, current_time, message)
                return 1
                
        except Exception as e:
            self.logger.error(f"ERROR: Failed to view file: {e}")
            return 1
    
    def list_files(self):
        """List all locked files."""
        try:
            files = self.file_locker.list_locked_files()
            
            if not files:
                self.logger.info("No locked files found.")
                return 0
            
            self.logger.info(f"\nLocked Files ({len(files)}):")
            self.logger.info("=" * 60)
            
            for idx, file_info in enumerate(files, 1):
                self.logger.info(f"{idx}. {file_info['title']}")
                self.logger.info(f"   Locked: {file_info['locked_at']}")
                if file_info.get('delay'):
                    self.logger.info(f"   Delay: {file_info['delay']}")
                self.logger.info(f"   Schedule: {self._format_schedule_summary(file_info['schedule'])}")
                self.logger.info("")
            
            return 0
            
        except Exception as e:
            self.logger.error(f"ERROR: Failed to list files: {e}")
            return 1
    
    def _parse_schedule(self, args):
        """Parse schedule from command line arguments."""
        # Priority: schedule_file > set_week > schedule
        if hasattr(args, 'schedule_file') and args.schedule_file:
            return self.schedule_manager.parse_schedule_file(args.schedule_file)
        elif hasattr(args, 'set_week') and args.set_week:
            return self.schedule_manager.parse_set_week(args.set_week)
        elif hasattr(args, 'schedule') and args.schedule:
            return self.schedule_manager.parse_schedule_string(args.schedule)
        else:
            self.logger.error("ERROR: No schedule specified. Use --schedule, --schedule-file, or --set-week.")
            return None
    
    def _display_content(self, metadata, content):
        """Display the unlocked file content."""
        print("\n" + "=" * 60)
        print(f"File: {metadata['title']}")
        print("=" * 60)
        print(content)
        print("=" * 60 + "\n")
    
    def _display_lock_info(self, metadata, day_name, current_time, message):
        """Display lock information when file is not accessible."""
        print("\n" + "=" * 60)
        print(f"File \"{metadata['title']}\" is currently locked.")
        print("=" * 60)
        print(message)
        print("\nWeekly Schedule:")
        print("-" * 60)
        
        for day in ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']:
            if day in metadata['schedule'] and metadata['schedule'][day]:
                ranges = ', '.join(metadata['schedule'][day])
                print(f"  {day.capitalize()[:3]}: {ranges}")
            else:
                print(f"  {day.capitalize()[:3]}: Not allowed")
        
        print("=" * 60 + "\n")
    
    def _format_schedule_summary(self, schedule):
        """Format schedule for summary display."""
        active_days = [day[:3].capitalize() for day, times in schedule.items() if times]
        if len(active_days) == 7:
            return "All days"
        elif not active_days:
            return "No days"
        else:
            return ", ".join(active_days)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="TimedVault - Secure file encryption with time-based access control",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  Lock a file:
    python file_time_locker.py -l notes.txt --title notes --set-week "09:00-17:00"
    
  Lock with custom schedule:
    python file_time_locker.py -l notes.txt -s "mon:09:00-17:00;tue:10:00-15:00"
    
  Lock with delay:
    python file_time_locker.py -l notes.txt --set-week "09:00-17:00" --delay 10m
    
  View a file:
    python file_time_locker.py -v notes
    
  List all locked files:
    python file_time_locker.py -L
    
  Build executable:
    python file_time_locker.py --build-exe
        """
    )
    
    # Main actions
    parser.add_argument('-l', '--lock', metavar='FILE', help='Lock a text file')
    parser.add_argument('-v', '--view', metavar='TITLE', help='View/unlock a locked file')
    parser.add_argument('-L', '--list', action='store_true', help='List all locked files')
    
    # Lock options
    parser.add_argument('--title', help='Title for the locked file (default: filename)')
    parser.add_argument('-s', '--schedule', help='Schedule string (e.g., "mon:09:00-17:00;tue:10:00-15:00")')
    parser.add_argument('-S', '--schedule-file', metavar='FILE', help='JSON file with schedule')
    parser.add_argument('--set-week', metavar='TIMES', help='Apply same schedule to all days (e.g., "09:00-17:00")')
    parser.add_argument('-d', '--delay', help='Delay before showing content (e.g., 10s, 10m, 2h)')
    parser.add_argument('--notes', help='Optional notes for the locked file')
    parser.add_argument('-o', '--overwrite', action='store_true', help='Overwrite existing locked file')
    
    # Build options
    parser.add_argument('--build-exe', action='store_true', help='Build executable with embedded key')
    parser.add_argument('--gen-key', action='store_true', help='Generate a new Fernet key (dev only)')
    
    # General options
    parser.add_argument('-V', '--verbose', action='store_true', help='Enable verbose output')
    parser.add_argument('--version', action='version', version=f'TimedVault {VERSION}')
    
    args = parser.parse_args()
    
    # Handle special commands
    if args.gen_key:
        from cryptography.fernet import Fernet
        key = Fernet.generate_key()
        print(f"Generated Key: {key.decode()}")
        return 0
    
    if args.build_exe:
        builder = ExeBuilder(Logger(verbose=args.verbose))
        return builder.build()
    
    # Initialize application
    app = TimedVault(MASTER_KEY, verbose=args.verbose)
    
    # Execute main actions
    if args.lock:
        return app.lock_file(args)
    elif args.view:
        return app.view_file(args)
    elif args.list:
        return app.list_files()
    else:
        parser.print_help()
        return 0


if __name__ == "__main__":
    sys.exit(main())
