#!/usr/bin/env python3
"""
Test script to verify TimedVault installation and functionality.
"""

import sys
import subprocess
from pathlib import Path


def run_command(cmd, description):
    """Run a command and print results."""
    print(f"\n{'='*60}")
    print(f"Testing: {description}")
    print(f"Command: {' '.join(cmd)}")
    print(f"{'='*60}")
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode == 0:
        print("✓ SUCCESS")
        if result.stdout:
            print(result.stdout)
    else:
        print("✗ FAILED")
        if result.stderr:
            print(result.stderr)
    
    return result.returncode == 0


def main():
    """Run tests."""
    print("\n" + "="*60)
    print("TimedVault - Installation & Functionality Tests")
    print("="*60)
    
    project_root = Path(__file__).parent
    main_script = project_root / "file_time_locker.py"
    
    if not main_script.exists():
        print(f"\n✗ ERROR: {main_script} not found!")
        return 1
    
    tests_passed = 0
    tests_failed = 0
    
    # Test 1: Check dependencies
    print("\n\n" + "="*60)
    print("TEST 1: Checking Dependencies")
    print("="*60)
    
    deps = ['cryptography', 'requests']
    all_deps_ok = True
    
    for dep in deps:
        result = subprocess.run(
            [sys.executable, "-m", "pip", "show", dep],
            capture_output=True
        )
        if result.returncode == 0:
            print(f"✓ {dep} installed")
        else:
            print(f"✗ {dep} NOT installed")
            all_deps_ok = False
    
    if all_deps_ok:
        tests_passed += 1
        print("\n✓ All dependencies installed")
    else:
        tests_failed += 1
        print("\n✗ Some dependencies missing")
        print("\nRun: pip install -r requirements.txt")
    
    # Test 2: Help command
    if run_command(
        [sys.executable, str(main_script), "--help"],
        "Help Command"
    ):
        tests_passed += 1
    else:
        tests_failed += 1
    
    # Test 3: Generate key
    if run_command(
        [sys.executable, str(main_script), "--gen-key"],
        "Key Generation"
    ):
        tests_passed += 1
    else:
        tests_failed += 1
    
    # Test 4: Create test file and lock it
    test_file = project_root / "test_sample.txt"
    try:
        with open(test_file, 'w') as f:
            f.write("This is a test file for TimedVault.\n")
        
        if run_command(
            [sys.executable, str(main_script), 
             "-l", str(test_file), 
             "--title", "test_sample",
             "--set-week", "00:00-23:59",
             "--overwrite"],
            "Lock File (accessible all day)"
        ):
            tests_passed += 1
        else:
            tests_failed += 1
        
        # Test 5: List files
        if run_command(
            [sys.executable, str(main_script), "--list"],
            "List Locked Files"
        ):
            tests_passed += 1
        else:
            tests_failed += 1
        
        # Test 6: View file (requires internet)
        print("\n" + "="*60)
        print("Testing: View Locked File (requires internet)")
        print(f"Command: python file_time_locker.py -v test_sample")
        print("="*60)
        print("\nNote: This test requires internet connection for time verification.")
        print("If it fails, check your internet connection.")
        
        if run_command(
            [sys.executable, str(main_script), "-v", "test_sample"],
            "View Locked File"
        ):
            tests_passed += 1
        else:
            tests_failed += 1
            print("\n⚠ This may have failed due to no internet connection.")
        
    except Exception as e:
        print(f"\n✗ Test file creation failed: {e}")
        tests_failed += 1
    finally:
        # Cleanup
        if test_file.exists():
            test_file.unlink()
    
    # Summary
    print("\n\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    print(f"Tests Passed: {tests_passed}")
    print(f"Tests Failed: {tests_failed}")
    
    if tests_failed == 0:
        print("\n✓ All tests passed! TimedVault is ready to use.")
        print("\nTry these commands:")
        print("  python file_time_locker.py -l sample.txt --title sample --set-week \"09:00-17:00\"")
        print("  python file_time_locker.py -v sample")
        print("  python file_time_locker.py -L")
        return 0
    else:
        print(f"\n✗ {tests_failed} test(s) failed.")
        print("\nPlease check the errors above and:")
        print("  1. Install dependencies: pip install -r requirements.txt")
        print("  2. Check internet connection (for time verification)")
        print("  3. Review error messages")
        return 1


if __name__ == "__main__":
    sys.exit(main())
