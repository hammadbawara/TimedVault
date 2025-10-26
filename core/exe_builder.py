"""
EXE Builder Module
Handles building executable with embedded random key.
"""

import subprocess
import sys
from pathlib import Path
from cryptography.fernet import Fernet


class ExeBuilder:
    """Manages building executable with embedded key."""
    
    def __init__(self, logger):
        """Initialize ExeBuilder with logger."""
        self.logger = logger
        self.project_root = Path(__file__).parent.parent
        self.main_file = self.project_root / "file_time_locker.py"
    
    def build(self) -> int:
        """
        Build executable with embedded random key.
        
        Returns:
            Exit code (0 for success)
        """
        try:
            self.logger.info("Starting EXE build process...")
            self.logger.info("=" * 60)
            
            # Step 1: Generate new key
            self.logger.info("Step 1: Generating new encryption key...")
            new_key = Fernet.generate_key()
            self.logger.info(f"✓ Generated key: {new_key.decode()[:20]}...")
            
            # Step 2: Create modified source file
            self.logger.info("\nStep 2: Creating build version with embedded key...")
            build_file = self._create_build_file(new_key)
            if not build_file:
                return 1
            self.logger.info(f"✓ Build file created: {build_file}")
            
            # Step 3: Check PyInstaller
            self.logger.info("\nStep 3: Checking PyInstaller...")
            if not self._check_pyinstaller():
                self.logger.info("Installing PyInstaller...")
                if not self._install_pyinstaller():
                    return 1
            self.logger.info("✓ PyInstaller ready")
            
            # Step 4: Build executable
            self.logger.info("\nStep 4: Building executable...")
            if not self._run_pyinstaller(build_file):
                return 1
            
            # Step 5: Cleanup
            self.logger.info("\nStep 5: Cleaning up...")
            self._cleanup(build_file)
            
            self.logger.info("\n" + "=" * 60)
            self.logger.info("✓ Build complete!")
            self.logger.info(f"Executable location: dist/file_time_locker.exe")
            self.logger.info("=" * 60)
            
            return 0
            
        except Exception as e:
            self.logger.error(f"Build failed: {e}")
            return 1
    
    def _create_build_file(self, new_key: bytes) -> Path:
        """Create a modified version of the main file with embedded key."""
        try:
            # Read original file
            with open(self.main_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Replace placeholder with new key
            placeholder = 'MASTER_KEY = b"<PLACEHOLDER_KEY_WILL_BE_GENERATED_AT_BUILD_TIME>"'
            new_line = f'MASTER_KEY = {repr(new_key)}'
            
            if placeholder not in content:
                self.logger.error("ERROR: Could not find key placeholder in source file.")
                return None
            
            content = content.replace(placeholder, new_line)
            
            # Write to build file
            build_file = self.project_root / "file_time_locker_build.py"
            with open(build_file, 'w', encoding='utf-8') as f:
                f.write(content)
            
            return build_file
            
        except Exception as e:
            self.logger.error(f"Failed to create build file: {e}")
            return None
    
    def _check_pyinstaller(self) -> bool:
        """Check if PyInstaller is installed."""
        try:
            result = subprocess.run(
                [sys.executable, "-m", "pip", "show", "pyinstaller"],
                capture_output=True,
                text=True
            )
            return result.returncode == 0
        except:
            return False
    
    def _install_pyinstaller(self) -> bool:
        """Install PyInstaller."""
        try:
            self.logger.info("Installing PyInstaller (this may take a minute)...")
            result = subprocess.run(
                [sys.executable, "-m", "pip", "install", "pyinstaller"],
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                self.logger.info("✓ PyInstaller installed successfully")
                return True
            else:
                self.logger.error(f"Failed to install PyInstaller: {result.stderr}")
                return False
                
        except Exception as e:
            self.logger.error(f"Error installing PyInstaller: {e}")
            return False
    
    def _run_pyinstaller(self, build_file: Path) -> bool:
        """Run PyInstaller to create executable."""
        try:
            # PyInstaller command
            cmd = [
                sys.executable, "-m", "PyInstaller",
                "--onefile",
                "--name", "file_time_locker",
                "--clean",
                str(build_file)
            ]
            
            self.logger.verbose(f"Running: {' '.join(cmd)}")
            
            result = subprocess.run(
                cmd,
                cwd=str(self.project_root),
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                self.logger.info("✓ Executable built successfully")
                return True
            else:
                self.logger.error(f"PyInstaller failed: {result.stderr}")
                return False
                
        except Exception as e:
            self.logger.error(f"Error running PyInstaller: {e}")
            return False
    
    def _cleanup(self, build_file: Path):
        """Clean up temporary build files."""
        try:
            # Remove build file
            if build_file.exists():
                build_file.unlink()
                self.logger.verbose(f"Removed: {build_file}")
            
            # Remove spec file
            spec_file = self.project_root / "file_time_locker.spec"
            if spec_file.exists():
                spec_file.unlink()
                self.logger.verbose(f"Removed: {spec_file}")
            
            # Note: Keep build/ and dist/ folders for user inspection
            
        except Exception as e:
            self.logger.verbose(f"Cleanup warning: {e}")
