#!/usr/bin/env python3
"""
TimedVault - Usage Examples
Interactive demonstration of common commands.
"""

def print_section(title):
    """Print a section header."""
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70 + "\n")


def main():
    """Display usage examples."""
    print("\n" + "🔒"*35)
    print(" "*20 + "TIMEDVAULT - USAGE EXAMPLES")
    print("🔒"*35)
    
    print_section("1. BASIC LOCKING")
    
    print("Lock a file with all-week access (9 AM - 5 PM):")
    print("  python file_time_locker.py -l myfile.txt --title myfile --set-week \"09:00-17:00\"")
    
    print("\nLock with custom title:")
    print("  python file_time_locker.py -l notes.txt --title \"my_notes\" --set-week \"09:00-17:00\"")
    
    print_section("2. CUSTOM SCHEDULES")
    
    print("Weekdays only (Monday-Friday):")
    print("  python file_time_locker.py -l work.txt -s \"mon:09:00-17:00;tue:09:00-17:00;wed:09:00-17:00;thu:09:00-17:00;fri:09:00-17:00\"")
    
    print("\nWeekends only:")
    print("  python file_time_locker.py -l weekend.txt -s \"sat:10:00-20:00;sun:10:00-20:00\"")
    
    print("\nDifferent times per day:")
    print("  python file_time_locker.py -l varied.txt -s \"mon:09:00-17:00;wed:10:00-14:00;fri:12:00-18:00\"")
    
    print("\nMultiple ranges per day (with lunch break):")
    print("  python file_time_locker.py -l work.txt -s \"mon:09:00-12:00|13:00-17:00\"")
    
    print_section("3. SCHEDULE FILES")
    
    print("Using a JSON schedule file:")
    print("  python file_time_locker.py -l myfile.txt -S example_schedule.json")
    
    print("\nCreate custom schedule file (schedule.json):")
    print("""  {
    "monday": ["09:00-17:00"],
    "tuesday": ["09:00-17:00"],
    "friday": ["14:00-20:00"]
  }""")
    
    print_section("4. DELAY TIMERS")
    
    print("10-second delay:")
    print("  python file_time_locker.py -l quick.txt --set-week \"09:00-17:00\" --delay 10s")
    
    print("\n5-minute delay:")
    print("  python file_time_locker.py -l medium.txt --set-week \"09:00-17:00\" --delay 5m")
    
    print("\n2-hour delay:")
    print("  python file_time_locker.py -l long.txt --set-week \"09:00-17:00\" --delay 2h")
    
    print_section("5. VIEWING FILES")
    
    print("View a locked file:")
    print("  python file_time_locker.py -v myfile")
    
    print("\nView with verbose output:")
    print("  python file_time_locker.py -v myfile --verbose")
    
    print_section("6. FILE MANAGEMENT")
    
    print("List all locked files:")
    print("  python file_time_locker.py -L")
    
    print("\nList with verbose details:")
    print("  python file_time_locker.py -L --verbose")
    
    print("\nOverwrite existing locked file:")
    print("  python file_time_locker.py -l myfile.txt --title myfile --set-week \"09:00-17:00\" -o")
    
    print_section("7. BUILDING EXECUTABLE")
    
    print("Build executable (method 1):")
    print("  python file_time_locker.py --build-exe")
    
    print("\nBuild executable (method 2):")
    print("  python build_exe.py")
    
    print("\nGenerate encryption key (dev only):")
    print("  python file_time_locker.py --gen-key")
    
    print_section("8. PRACTICAL USE CASES")
    
    print("Study materials (accessible only during study hours):")
    print("  python file_time_locker.py -l textbook.txt --title textbook -s \"mon:18:00-22:00;tue:18:00-22:00;wed:18:00-22:00;thu:18:00-22:00;fri:18:00-22:00\"")
    
    print("\nJournal with thinking time (10-minute delay):")
    print("  python file_time_locker.py -l journal.txt --title journal --set-week \"20:00-23:00\" --delay 10m")
    
    print("\nWeekend reading material:")
    print("  python file_time_locker.py -l book.txt --title book -s \"sat:10:00-22:00;sun:10:00-22:00\"")
    
    print("\nWork documents (office hours only):")
    print("  python file_time_locker.py -l work_doc.txt --title work -s \"mon:09:00-17:00;tue:09:00-17:00;wed:09:00-17:00;thu:09:00-17:00;fri:09:00-15:00\"")
    
    print_section("9. TESTING")
    
    print("Test with 24-hour access (for debugging):")
    print("  python file_time_locker.py -l test.txt --title test --set-week \"00:00-23:59\"")
    
    print("\nRun installation tests:")
    print("  python test_installation.py")
    
    print_section("10. GETTING HELP")
    
    print("Show help:")
    print("  python file_time_locker.py --help")
    
    print("\nShow version:")
    print("  python file_time_locker.py --version")
    
    print("\nEnable verbose mode (for any command):")
    print("  python file_time_locker.py <command> --verbose")
    
    print("\n" + "="*70)
    print("For more details, see:")
    print("  - README.md (full documentation)")
    print("  - QUICKSTART.md (quick reference)")
    print("  - IMPLEMENTATION.md (technical details)")
    print("="*70 + "\n")


if __name__ == "__main__":
    main()
