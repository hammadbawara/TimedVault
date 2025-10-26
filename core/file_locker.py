"""
File Locker Module
Handles encryption, decryption, and storage of locked files.
"""

import json
from pathlib import Path
from typing import Optional, Tuple, List, Dict
from cryptography.fernet import Fernet, InvalidToken


class FileLocker:
    """Manages file encryption and decryption."""
    
    LOCKED_DIR = "lockedfiles"
    
    def __init__(self, master_key: bytes, logger):
        """
        Initialize FileLocker with master key.
        
        Args:
            master_key: Fernet encryption key
            logger: Logger instance
        """
        self.logger = logger
        
        # Validate and initialize Fernet
        try:
            # Handle placeholder key for development
            if master_key == b"<PLACEHOLDER_KEY_WILL_BE_GENERATED_AT_BUILD_TIME>":
                self.logger.verbose("Warning: Using placeholder key. Generate a real key for production.")
                # Generate temporary key for testing
                master_key = Fernet.generate_key()
            
            self.cipher = Fernet(master_key)
        except Exception as e:
            self.logger.error(f"ERROR: Invalid master key: {e}")
            raise
        
        # Ensure locked directory exists
        self.locked_path = Path(self.LOCKED_DIR)
        self.locked_path.mkdir(exist_ok=True)
    
    def lock_file(self, title: str, content: str, metadata: Dict, overwrite: bool = False) -> bool:
        """
        Encrypt and save a file.
        
        Args:
            title: File title
            content: Plaintext content
            metadata: Metadata dictionary
            overwrite: Whether to overwrite existing file
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Check if file exists
            output_path = self.locked_path / f"{title}.enc"
            if output_path.exists() and not overwrite:
                self.logger.error(f"File already exists: {output_path}")
                return False
            
            # Create payload
            payload = {
                "meta": metadata,
                "content": content
            }
            
            # Convert to JSON
            payload_json = json.dumps(payload, ensure_ascii=False)
            
            # Encrypt
            encrypted_data = self.cipher.encrypt(payload_json.encode('utf-8'))
            
            # Save to file
            with open(output_path, 'wb') as f:
                f.write(encrypted_data)
            
            self.logger.verbose(f"File encrypted and saved: {output_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to lock file: {e}")
            return False
    
    def unlock_file(self, title: str) -> Optional[Tuple[Dict, str]]:
        """
        Decrypt and load a file.
        
        Args:
            title: File title (without .enc extension)
            
        Returns:
            Tuple of (metadata, content) or None if failed
        """
        try:
            # Find the file
            file_path = self.locked_path / f"{title}.enc"
            
            if not file_path.exists():
                self.logger.error(f"ERROR: File not found: {title}.enc")
                return None
            
            # Read encrypted data
            with open(file_path, 'rb') as f:
                encrypted_data = f.read()
            
            # Decrypt
            try:
                decrypted_data = self.cipher.decrypt(encrypted_data)
            except InvalidToken:
                self.logger.error("ERROR: File corrupted or wrong key.")
                return None
            
            # Parse JSON
            payload = json.loads(decrypted_data.decode('utf-8'))
            
            metadata = payload.get('meta', {})
            content = payload.get('content', '')
            
            self.logger.verbose(f"File decrypted successfully: {title}")
            return metadata, content
            
        except json.JSONDecodeError:
            self.logger.error("ERROR: File corrupted or wrong key.")
            return None
        except Exception as e:
            self.logger.error(f"ERROR: Failed to unlock file: {e}")
            return None
    
    def list_locked_files(self) -> List[Dict]:
        """
        List all locked files with their metadata.
        
        Returns:
            List of dictionaries with file information
        """
        try:
            files = []
            
            # Scan locked directory
            for file_path in self.locked_path.glob("*.enc"):
                try:
                    # Read and decrypt to get metadata
                    with open(file_path, 'rb') as f:
                        encrypted_data = f.read()
                    
                    decrypted_data = self.cipher.decrypt(encrypted_data)
                    payload = json.loads(decrypted_data.decode('utf-8'))
                    
                    metadata = payload.get('meta', {})
                    
                    files.append({
                        'title': metadata.get('title', file_path.stem),
                        'locked_at': metadata.get('locked_at', 'Unknown'),
                        'schedule': metadata.get('schedule', {}),
                        'delay': metadata.get('delay'),
                        'notes': metadata.get('notes')
                    })
                    
                except Exception as e:
                    self.logger.verbose(f"Skipping corrupted file: {file_path.name} ({e})")
                    continue
            
            return files
            
        except Exception as e:
            self.logger.error(f"Failed to list files: {e}")
            return []
    
    def delete_file(self, title: str) -> bool:
        """
        Delete a locked file.
        
        Args:
            title: File title (without .enc extension)
            
        Returns:
            True if successful, False otherwise
        """
        try:
            file_path = self.locked_path / f"{title}.enc"
            
            if not file_path.exists():
                self.logger.error(f"File not found: {title}.enc")
                return False
            
            file_path.unlink()
            self.logger.info(f"File deleted: {title}.enc")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to delete file: {e}")
            return False
