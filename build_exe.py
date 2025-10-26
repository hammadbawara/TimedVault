#!/usr/bin/env python3
"""
Standalone build script for TimedVault.
Alternative to using --build-exe flag.
"""

import sys
import subprocess
from pathlib import Path
from cryptography.fernet import Fernet


def main():
    """Build executable with embedded key."""
    print("=" * 70)
    print("TimedVault - Executable Builder")
    print("=" * 70)
    print()
    
    project_root = Path(__file__).parent
    main_file = project_root / "file_time_locker.py"
    
    if not main_file.exists():
        print("ERROR: file_time_locker.py not found!")
        return 1
    
    # Step 1: Generate key
    print("Step 1: Generating encryption key...")
    new_key = Fernet.generate_key()
    print(f"✓ Key generated: {new_key.decode()[:25]}...")
    print()
    
    # Step 2: Create build file
    print("Step 2: Creating build version...")
    try:
        with open(main_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        placeholder = 'MASTER_KEY = b"<PLACEHOLDER_KEY_WILL_BE_GENERATED_AT_BUILD_TIME>"'
        new_line = f'MASTER_KEY = {repr(new_key)}'
        
        if placeholder not in content:
            print("ERROR: Could not find key placeholder!")
            return 1
        
        content = content.replace(placeholder, new_line)
        
        build_file = project_root / "file_time_locker_build.py"
        with open(build_file, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"✓ Build file created: {build_file.name}")
        print()
        
    except Exception as e:
        print(f"ERROR: Failed to create build file: {e}")
        return 1
    
    # Step 3: Check/install PyInstaller
    print("Step 3: Checking PyInstaller...")
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pip", "show", "pyinstaller"],
            capture_output=True
        )
        
        if result.returncode != 0:
            print("Installing PyInstaller...")
            result = subprocess.run(
                [sys.executable, "-m", "pip", "install", "pyinstaller"],
                capture_output=True,
                text=True
            )
            if result.returncode != 0:
                print(f"ERROR: Failed to install PyInstaller: {result.stderr}")
                return 1
            print("✓ PyInstaller installed")
        else:
            print("✓ PyInstaller already installed")
        print()
        
    except Exception as e:
        print(f"ERROR: {e}")
        return 1
    
    # Step 4: Build
    print("Step 4: Building executable...")
    print("(This may take a few minutes...)")
    print()
    try:
        cmd = [
            sys.executable, "-m", "PyInstaller",
            "--onefile",
            "--name", "file_time_locker",
            "--clean",
            str(build_file)
        ]
        
        result = subprocess.run(cmd, cwd=str(project_root))
        
        if result.returncode != 0:
            print("ERROR: PyInstaller build failed!")
            return 1
        
        print()
        print("✓ Build successful!")
        print()
        
    except Exception as e:
        print(f"ERROR: Build failed: {e}")
        return 1
    
    # Step 5: Cleanup
    print("Step 5: Cleaning up...")
    try:
        if build_file.exists():
            build_file.unlink()
            print(f"✓ Removed: {build_file.name}")
        
        spec_file = project_root / "file_time_locker.spec"
        if spec_file.exists():
            spec_file.unlink()
            print(f"✓ Removed: {spec_file.name}")
        
        print()
    except Exception as e:
        print(f"Warning: Cleanup error: {e}")
    
    # Done
    print("=" * 70)
    print("BUILD COMPLETE!")
    print("=" * 70)
    print()
    print(f"Executable location: {project_root / 'dist' / 'file_time_locker.exe'}")
    print()
    print("You can now distribute the executable.")
    print("Note: The embedded key is unique to this build.")
    print()
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
