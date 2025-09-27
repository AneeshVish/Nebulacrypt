"""
NEBULACRYPT Core System Controller - Fixed Version
"""

import os
import sys
import json
import base64
import time
import logging
import hashlib
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, Union

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('nebulacrypt.log')
    ]
)
logger = logging.getLogger('NEBULACRYPT')

class SimpleCipher:
    """A simplified cipher implementation for NEBULACRYPT."""
    
    def __init__(self, key: bytes):
        self.key = key
        self.sbox = list(range(256))
        self._initialize_sbox()
    
    def _initialize_sbox(self):
        """Initialize the substitution box using the key."""
        j = 0
        for i in range(256):
            j = (j + self.sbox[i] + self.key[i % len(self.key)]) % 256
            self.sbox[i], self.sbox[j] = self.sbox[j], self.sbox[i]
    
    def encrypt(self, data: bytes) -> bytes:
        """Encrypt data using the cipher."""
        result = bytearray()
        i = j = 0
        
        for byte in data:
            i = (i + 1) % 256
            j = (j + self.sbox[i]) % 256
            self.sbox[i], self.sbox[j] = self.sbox[j], self.sbox[i]
            result.append(byte ^ self.sbox[(self.sbox[i] + self.sbox[j]) % 256])
        
        return bytes(result)
    
    def decrypt(self, data: bytes) -> bytes:
        """Decrypt data (same as encryption in this cipher)."""
        return self.encrypt(data)
    
    def get_state(self) -> Dict[str, Any]:
        """Get the current cipher state for serialization."""
        return {
            'sbox': self.sbox,
            'key': base64.b64encode(self.key).decode('ascii')
        }
    
    @classmethod
    def from_state(cls, state: Dict[str, Any]) -> 'SimpleCipher':
        """Create a cipher instance from a serialized state."""
        key = base64.b64decode(state['key'])
        cipher = cls(key)
        cipher.sbox = state['sbox']
        return cipher

class NEBULACRYPTCore:
    """Core NEBULACRYPT encryption/decryption system."""
    
    def __init__(self, debug_mode: bool = False):
        """Initialize the NEBULACRYPT core."""
        self.debug_mode = debug_mode
        self.logger = logger
        self.cipher = None
        
        if debug_mode:
            logger.warning("DEBUG MODE ENABLED - Security restrictions may be bypassed")
    
    def _generate_session_id(self) -> str:
        """Generate a unique session ID."""
        return base64.b64encode(os.urandom(16)).decode('ascii')
    
    def _derive_key(self, passphrase: str, salt: bytes = None) -> bytes:
        """Derive a key from a passphrase and salt."""
        if salt is None:
            salt = os.urandom(16)
        
        # Simple key derivation (for demonstration only - use PBKDF2 or similar in production)
        key = passphrase.encode('utf-8') + salt
        for _ in range(1000):
            key = hashlib.sha256(key).digest()
        
        return key[:32]  # Return 32 bytes (256 bits) for AES-256
    
    def encrypt(self, data: bytes, passphrase: str) -> Dict[str, Any]:
        """Encrypt data with a passphrase."""
        try:
            logger.info("Starting encryption...")
            
            # Generate a random salt
            salt = os.urandom(16)
            
            # Derive key from passphrase and salt
            key = self._derive_key(passphrase, salt)
            
            # Initialize cipher
            self.cipher = SimpleCipher(key)
            
            # Encrypt the data
            encrypted_data = self.cipher.encrypt(data)
            
            # Get the cipher state
            cipher_state = self.cipher.get_state()
            
            # Create the result package
            result = {
                'version': '1.0',
                'salt': base64.b64encode(salt).decode('ascii'),
                'encrypted_data': base64.b64encode(encrypted_data).decode('ascii'),
                'cipher_state': cipher_state,
                'metadata': {
                    'original_length': len(data),
                    'timestamp': datetime.now().isoformat(),
                    'debug_mode': self.debug_mode
                }
            }
            
            logger.info("Encryption completed successfully")
            return result
            
        except Exception as e:
            logger.error(f"Encryption failed: {str(e)}", exc_info=True)
            raise
    
    def decrypt(self, encrypted_package: Dict[str, Any], passphrase: str) -> Optional[bytes]:
        """Decrypt data with a passphrase."""
        try:
            logger.info("Starting decryption...")
            
            # Extract components from the package
            salt = base64.b64decode(encrypted_package['salt'])
            encrypted_data = base64.b64decode(encrypted_package['encrypted_data'])
            cipher_state = encrypted_package['cipher_state']
            
            # Derive the same key
            key = self._derive_key(passphrase, salt)
            
            # Recreate the cipher from the saved state
            self.cipher = SimpleCipher.from_state(cipher_state)
            
            # Decrypt the data
            decrypted_data = self.cipher.decrypt(encrypted_data)
            
            logger.info("Decryption completed successfully")
            return decrypted_data
            
        except Exception as e:
            logger.error(f"Decryption failed: {str(e)}", exc_info=True)
            return None

def test_encryption_decryption():
    """Test the encryption and decryption process."""
    print("=== NEBULACRYPT Encryption/Decryption Test ===\n")
    
    try:
        # Initialize NEBULACRYPT
        nebula = NEBULACRYPTCore(debug_mode=True)
        
        # Test data
        test_message = b"This is a secret message for testing NEBULACRYPT"
        passphrase = "test123"
        
        print("1. Encrypting test message...")
        encrypted = nebula.encrypt(test_message, passphrase)
        
        # Save the encrypted package
        with open('test_encrypted.json', 'w') as f:
            json.dump(encrypted, f, indent=2)
        print("   ✓ Encryption successful")
        print(f"   Saved to: test_encrypted.json")
        
        print("\n2. Decrypting the message...")
        decrypted = nebula.decrypt(encrypted, passphrase)
        
        if decrypted is None:
            print("❌ Decryption failed")
            return False
        
        print("   ✓ Decryption successful")
        
        # Compare results
        if decrypted == test_message:
            print("\n✅ Test passed! Original and decrypted messages match.")
            print(f"   Original: {test_message}")
            print(f"   Decrypted: {decrypted}")
            return True
        else:
            print("\n❌ Test failed: Original and decrypted messages don't match.")
            print(f"   Original: {test_message}")
            print(f"   Decrypted: {decrypted}")
            return False
            
    except Exception as e:
        print(f"\n❌ Test failed with error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    import hashlib  # Import here to avoid circular imports
    
    if test_encryption_decryption():
        sys.exit(0)
    else:
        sys.exit(1)
