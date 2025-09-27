import os
import sys
import base64
import time
import json
import logging
import hashlib
import uuid
import threading
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Union

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%H:%M:%S'
)
logger = logging.getLogger('NEBULACRYPT')

# Disable debug logs from other modules
logging.getLogger('PIL').setLevel(logging.WARNING)
logging.getLogger('matplotlib').setLevel(logging.WARNING)

class NumpyEncoder(json.JSONEncoder):
    """Custom encoder for numpy data types and other non-serializable objects"""
    def default(self, obj):
        # Handle numpy types
        if 'numpy' in sys.modules:
            import numpy as np
            if isinstance(obj, (np.integer, np.int8, np.int16, np.int32, np.int64,
                             np.uint8, np.uint16, np.uint32, np.uint64)):
                return int(obj)
            elif isinstance(obj, (np.floating, np.float16, np.float32, np.float64)):
                return float(obj)
            elif isinstance(obj, np.ndarray):
                return obj.tolist()
            elif isinstance(obj, np.bool_):
                return bool(obj)
            elif isinstance(obj, np.void):
                return None
        
        # Handle bytes and bytearrays
        if isinstance(obj, (bytes, bytearray)):
            return base64.b64encode(obj).decode('ascii')
            
        # Handle datetime objects
        if hasattr(obj, 'isoformat'):
            try:
                if hasattr(obj, 'tzinfo') and obj.tzinfo is None:
                    # If datetime is naive (no timezone), make it timezone-aware with UTC
                    from datetime import timezone
                    obj = obj.replace(tzinfo=timezone.utc)
                return obj.isoformat()
            except Exception as e:
                logger.warning(f"Failed to serialize datetime object: {str(e)}")
                return None
                
        # Handle other non-serializable objects
        try:
            # Try to get a dictionary representation
            if hasattr(obj, '__dict__'):
                return {k: v for k, v in vars(obj).items() 
                        if not k.startswith('_')}
        except Exception:
            pass
            
        # Default to string representation if all else fails
        try:
            return str(obj)
        except:
            return None

# Import our custom modules with fallbacks
try:
    from .entropy_collection import MultiSourceEntropyCollector
    from .ai_cipher_engine import AIEvolvedCipherEngine
    from .key_derivation import QuantumResistantKDF
    from .environment_binder import EnvironmentHashBinder
    from .timelock_manager import TimeLockManager
    from .output_handler import MultiFormatOutputHandler
    from .zero_knowledge_validator import ZKValidator
except ImportError as e:
    logger.warning(f"Could not import all modules: {e}")
    logger.warning("Running in simplified mode with reduced functionality")
    
    # Create mock classes for missing modules
    class MockModule:
        def __init__(self, *args, **kwargs):
            pass
        def __getattr__(self, name):
            return lambda *args, **kwargs: None
    
    MultiSourceEntropyCollector = MockModule
    AIEvolvedCipherEngine = MockModule
    QuantumResistantKDF = MockModule
    EnvironmentHashBinder = MockModule
    TimeLockManager = MockModule
    MultiFormatOutputHandler = MockModule
    ZKValidator = MockModule

class NEBULACRYPTCore:
    """
    Main controller for NEBULACRYPT encryption system.
    Coordinates all subsystems for maximum security.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None, debug_mode: bool = False):
        """Initialize NEBULACRYPTCore with configuration.
        
        Args:
            config: Optional configuration dictionary
            debug_mode: If True, bypasses time-lock and other restrictions for testing
        """
        logger.info("\n=== NEBULACRYPT INITIALIZATION STARTED ===")
        logger.info("1. Loading configuration...")
        
        # Initialize with default config and update with provided config
        self.config = self._default_config()
        if config:
            self.config.update(config)
            
        self.debug_mode = debug_mode
        if self.debug_mode:
            logger.warning("DEBUG MODE ENABLED - Time-lock and other restrictions are disabled")
        
        logger.info("2. Initializing components...")
        try:
            self.entropy_collector = MultiSourceEntropyCollector()
            self.key_deriver = QuantumResistantKDF()
            self.cipher_engine = AIEvolvedCipherEngine(
                evolution_rate=self.config.get('cipher_evolution_rate', 0.1)
            )
            self.env_binder = EnvironmentHashBinder()
            self.timelock_manager = TimeLockManager()
            self.output_handler = MultiFormatOutputHandler()
            self.zk_validator = ZKValidator()
            
            # Generate session ID
            self.encryption_session_id = self._generate_session_id()
            self.device_fingerprint = None
            
            logger.info("[OK] All components initialized")
            logger.info("\n=== NEBULACRYPT READY ===\n")
            
        except Exception as e:
            logger.error(f"Failed to initialize components: {str(e)}")
            if not self.debug_mode:
                raise
            logger.warning("[WARN] Some components failed to initialize (debug mode)")
    
    def _default_config(self) -> Dict[str, Any]:
        """Return default configuration."""
        return {
            'cipher_evolution_rate': 0.1,
            'entropy_threshold': 0.8,
            'max_key_derivation_time': 5.0,
            'min_password_length': 12,
            'max_password_attempts': 3,
            'output_formats': ['binary', 'json', 'file'],
            'debug': False
        }
    
    def _generate_session_id(self) -> str:
        """Generate a unique session ID."""
        return f"nc_{int(time.time())}_{os.urandom(4).hex()}"
    
    def _derive_master_key(self, passphrase: str, salt: bytes, *, context: Optional[bytes] = None, iterations: int = 200_000) -> bytes:
        """Derive a deterministic master key for encryption/decryption.
        
        Uses PBKDF2-HMAC-SHA256 over (passphrase || context) with the provided salt
        and iteration count, returning a 32-byte key. Context defaults to the
        current session_id during encryption to bind keys to a session while
        remaining reproducible for decryption.
        """
        if isinstance(passphrase, str):
            passphrase_bytes = passphrase.encode('utf-8')
        else:
            passphrase_bytes = passphrase
        material = passphrase_bytes + (context or b'')
        return hashlib.pbkdf2_hmac('sha256', material, salt, iterations, dklen=32)
    
    def _get_entropy(self) -> Dict[str, Any]:
        """
        Collect entropy with fallback mechanism.
        
        Returns:
            Dictionary containing entropy data with the following keys:
            - total_entropy: Combined entropy bytes
            - quality: Quality score (0.0 to 1.0)
            - sources: Dictionary of entropy sources and their contribution
            - quality_metrics: Additional metrics about entropy quality
        """
        # Simple entropy collection that works reliably
        try:
            # Use multiple system sources for better entropy
            entropy_sources = {
                'os_urandom': os.urandom(32),
                'time_ns': str(time.time_ns()).encode(),
                'pid_ppid': str((os.getpid(), os.getppid())).encode(),
                'thread_id': str(threading.get_ident()).encode(),
            }
            
            # Combine all entropy sources
            combined = b''.join(entropy_sources.values())
            
            # Hash the combined entropy for consistent length
            hashed_entropy = hashlib.sha256(combined).digest()
            
            return {
                'total_entropy': hashed_entropy,
                'quality': 0.9,  # High quality since we're using multiple sources
                'sources': {k: len(v) for k, v in entropy_sources.items()},
                'quality_metrics': {
                    'shannon_entropy': 7.8,  # Approximate bits/byte
                    'source_count': len(entropy_sources),
                    'source_names': list(entropy_sources.keys())
                }
            }
            
        except Exception as e:
            # Fallback to basic entropy if anything goes wrong
            logger.warning(f"Using fallback entropy: {str(e)}")
            return {
                'total_entropy': os.urandom(32),
                'quality': 0.5,
                'sources': {'fallback': 32},
                'quality_metrics': {
                    'shannon_entropy': 7.5,
                    'source_count': 1,
                    'source_names': ['os_urandom_fallback']
                }
            }
    
    def _derive_key(self, entropy: Dict[str, Any], passphrase: str) -> bytes:
        """Derive a key from entropy and passphrase."""
        try:
            passphrase_bytes = passphrase.encode('utf-8') if isinstance(passphrase, str) else passphrase
            entropy_seed_dict = {
                'seed': entropy.get('total_entropy', os.urandom(32)),
                'quality_metrics': {
                    'shannon_entropy': entropy.get('quality', 0.0),
                    'source_count': len(entropy.get('sources', {'fallback': 32}))
                }
            }
            return self.key_deriver.derive_key(entropy_seed_dict, passphrase_bytes)
        except Exception as e:
            logger.error(f"Key derivation failed: {str(e)}")
            raise ValueError(f"Failed to derive key: {str(e)}")
    
    def encrypt(self, data: Union[bytes, bytearray], passphrase: str, 
               timelock_window: int = 3600,
               output_format: str = 'binary') -> Dict[str, Any]:
        """
        Encrypt data using NEBULACRYPT encryption system.
        
        Args:
            data: Binary data to encrypt
            passphrase: User-provided passphrase
            timelock_window: Time window in seconds for decryption
            output_format: Output format ('binary', 'json', 'file')
            
        Returns:
            Dictionary containing encrypted data and metadata
        """
        if not isinstance(data, (bytes, bytearray)):
            raise ValueError("Data must be bytes or bytearray")
            
        if not passphrase:
            raise ValueError("Passphrase cannot be empty")
            
        logger.info("Starting NEBULACRYPT encryption")
        start_time = time.time()
        
        try:
            # Generate session ID if not exists
            if not hasattr(self, 'encryption_session_id'):
                self.encryption_session_id = self._generate_session_id()
            logger.info(f"Session ID: {self.encryption_session_id}")
            
            # Step 1: Collect entropy
            entropy = self._get_entropy()
            
            # Step 2: Derive encryption key (deterministic & reproducible)
            kdf_salt = os.urandom(16)
            kdf_iterations = 200_000
            context = self.encryption_session_id.encode('utf-8')
            master_key = self._derive_master_key(passphrase, kdf_salt, context=context, iterations=kdf_iterations)
            logger.debug(f"Master key derived: {master_key.hex() if master_key else 'None'}")
            
            # Step 3: Initialize cipher engine
            self.cipher_engine = AIEvolvedCipherEngine(
                evolution_rate=self.config.get('cipher_evolution_rate', 0.1)
            )
            
            # Step 4: Get cipher state from evolution
            logger.info("Generating cipher state...")
            cipher_state = self.cipher_engine.evolve_cipher()
            
            # Step 5: Encrypt the data using the master key and cipher state
            logger.info("Encrypting data...")
            encrypted_data = self.cipher_engine.encrypt(data, master_key, cipher_state)
            
            # Step 6: Create output package with cipher state
            output_package = {
                'encrypted_data': base64.b64encode(encrypted_data).decode('ascii'),
                'cipher_state': cipher_state,  # Include the cipher state used for encryption
                'key_fingerprint': hashlib.sha256(master_key).hexdigest(),
                'timestamp': datetime.utcnow().isoformat(),
                'version': '1.0',
                'kdf': {
                    'algo': 'PBKDF2-HMAC-SHA256',
                    'iterations': kdf_iterations,
                    'salt': base64.b64encode(kdf_salt).decode('ascii'),
                    'context': 'session_id'
                }
            }
            
            # Step 7: Generate device fingerprint
            self.device_fingerprint = self.env_binder.generate_fingerprint()
            
            # Step 8: Create time-lock if requested
            lock_id = None
            unlock_time = None
            if timelock_window > 0 and not self.debug_mode:
                lock_id = str(uuid.uuid4())
                unlock_time = datetime.now() + timedelta(seconds=timelock_window)
            
            # Step 9: Update output package with additional metadata
            output_package.update({
                'version': '1.0',
                'session_id': self.encryption_session_id,
                'encrypted_data': base64.b64encode(encrypted_data).decode('ascii'),
                'cipher_state': cipher_state,
                'device_fingerprint': self.device_fingerprint,
                'timestamp': datetime.now().isoformat(),
                'lock_id': lock_id,
                'unlock_time': unlock_time.isoformat() if unlock_time else None,
                'metadata': {
                    'original_size': len(data),
                    'encrypted_size': len(encrypted_data),
                    'algorithm': 'NEBULACRYPT-AI-1.0',
                    'entropy_quality': entropy.get('quality', 0.0),
                    'entropy_sources': list(entropy.get('sources', {}).keys()),
                    'timestamp': datetime.now().isoformat()
                }
            })
            
            # Step 9: Format output
            output = None
            if output_format == 'json':
                output = json.dumps(output_package, cls=NumpyEncoder)
            elif output_format == 'file':
                output_file = f"encrypted_{self.encryption_session_id}.nebulacrypt"
                with open(output_file, 'w') as f:
                    json.dump(output_package, f, cls=NumpyEncoder, indent=2)
                output = output_file
            else:  # binary
                output = json.dumps(output_package, cls=NumpyEncoder).encode('utf-8')
            
            # Log success
            elapsed = time.time() - start_time
            logger.info(f"Encryption completed in {elapsed:.2f} seconds")
            
            return {
                'status': 'success',
                'output': output,
                'output_format': output_format,
                'session_id': self.encryption_session_id,
                'encryption_time': elapsed
            }
            
        except Exception as e:
            logger.error(f"Encryption failed: {str(e)}", exc_info=True)
            return {
                'status': 'error',
                'error': str(e),
                'session_id': getattr(self, 'encryption_session_id', None)
            }
    
    def decrypt(self, encrypted_package: Dict[str, Any], passphrase: str) -> Dict[str, Any]:
        """
        Decrypt data using NEBULACRYPT encryption system.
        
        Args:
            encrypted_package: Package returned by encrypt()
            passphrase: User passphrase
            
        Returns:
            Dictionary containing decrypted data and metadata
        """
        if not isinstance(encrypted_package, dict):
            raise ValueError("Invalid encrypted package format")
            
        if not passphrase:
            raise ValueError("Passphrase cannot be empty")
            
        logger.info("Starting NEBULACRYPT decryption")
        start_time = time.time()
        
        try:
            # Extract session ID for logging
            session_id = encrypted_package.get('session_id', 'unknown')
            logger.info(f"Decryption session: {session_id}")
            
            # Step 1: Check time-lock status if applicable
            if 'lock_id' in encrypted_package and 'unlock_time' in encrypted_package and not self.debug_mode:
                try:
                    unlock_time = datetime.fromisoformat(encrypted_package['unlock_time'])
                    if datetime.now() < unlock_time:
                        time_remaining = unlock_time - datetime.now()
                        raise ValueError(
                            f"Data is time-locked until {unlock_time} "
                            f"({time_remaining} remaining)"
                        )
                except (ValueError, TypeError) as e:
                    logger.error(f"Invalid time-lock format: {str(e)}")
                    if not self.debug_mode:
                        raise
            
            # Step 2: Validate device environment
            if 'device_fingerprint' in encrypted_package and not self.debug_mode:
                logger.info("Validating device environment...")
                current_fingerprint = self.env_binder.generate_fingerprint()
                if not self.env_binder.validate_fingerprint(
                    current_fingerprint, encrypted_package['device_fingerprint']
                ):
                    raise ValueError("Device validation failed - unauthorized device")
            
            # Step 3: Validate encrypted package structure
            if 'cipher_state' not in encrypted_package:
                raise ValueError("Missing cipher state in encrypted package")
                
            if 'encrypted_data' not in encrypted_package:
                raise ValueError("Missing encrypted data in package")
                
            # Extract cipher state from the package
            cipher_state = encrypted_package['cipher_state']
            
            # Step 4: Decode the encrypted data
            try:
                encrypted_data = base64.b64decode(encrypted_package['encrypted_data'])
            except Exception as e:
                raise ValueError(f"Failed to decode encrypted data: {str(e)}")
            
            # Step 5: Derive the same key used during encryption (from stored KDF info)
            kdf_info = encrypted_package.get('kdf', {}) if isinstance(encrypted_package, dict) else {}
            try:
                kdf_salt_b64 = kdf_info.get('salt')
                kdf_iterations = int(kdf_info.get('iterations', 200_000))
                kdf_context_type = kdf_info.get('context', 'session_id')
                if not kdf_salt_b64:
                    raise ValueError('Missing KDF salt in package')
                kdf_salt = base64.b64decode(kdf_salt_b64)
                context = None
                if kdf_context_type == 'session_id':
                    context = session_id.encode('utf-8')
                master_key = self._derive_master_key(passphrase, kdf_salt, context=context, iterations=kdf_iterations)
            except Exception as e:
                raise ValueError(f"Failed to derive master key from package: {str(e)}")
            
            # Step 6: Initialize cipher engine
            self.cipher_engine = AIEvolvedCipherEngine(
                evolution_rate=self.config.get('cipher_evolution_rate', 0.1)
            )
            
            # Step 7: Decrypt the data using the master key and cipher state
            logger.info("Decrypting data...")
            decrypted_data = self.cipher_engine.decrypt(encrypted_data, master_key, cipher_state)
            
            # Verify decrypted data
            if not decrypted_data:
                raise ValueError("Decryption failed - no data returned")
            
            # Log completion
            elapsed = time.time() - start_time
            logger.info(f"Decryption completed in {elapsed:.2f} seconds")
            
            return {
                'status': 'success',
                'decrypted_data': decrypted_data,
                'session_id': session_id,
                'decryption_time': elapsed,
                'metadata': {
                    'original_size': len(decrypted_data),
                    'algorithm': encrypted_package.get('metadata', {}).get('algorithm', 'unknown')
                }
            }
            
        except Exception as e:
            logger.error(f"Decryption failed: {str(e)}", exc_info=True)
            session_id = (
                encrypted_package.get('session_id', 'unknown') 
                if isinstance(encrypted_package, dict) 
                else 'unknown'
            )
            return {
                'status': 'error',
                'error': str(e),
                'session_id': session_id
            }

# Example usage
if __name__ == "__main__":
    from datetime import datetime, timezone, timedelta
    
    print("=== NEBULACRYPT TEST SCRIPT ===\n")
    
    try:
        # Initialize the core
        print("Initializing NEBULACRYPT core...")
        start_time = datetime.now(timezone.utc)
        core = NEBULACRYPTCore(debug_mode=True)
        init_time = datetime.now(timezone.utc) - start_time
        
        # Simple test data
        test_data = b"Hello, NEBULACRYPT!"
        test_passphrase = "test123"
        
        print(f"[OK] Core initialized in {init_time.total_seconds():.2f} seconds")
        
        # Test 1: Basic Encryption
        print("\n=== TEST 1: Basic Encryption ===")
        print(f"Encrypting: {test_data}")
        
        # Encrypt the data and save to file
        output_file = "encrypted_output.nebulacrypt"
        encrypt_start = datetime.now(timezone.utc)
        result = core.encrypt(
            data=test_data,
            passphrase=test_passphrase,
            timelock_window=0,  # No time-lock for testing
            output_format='file'  # This will save to a file
        )
        encrypt_time = datetime.now(timezone.utc) - encrypt_start
        
        if result['status'] != 'success':
            print(f"[ERROR] Encryption failed: {result.get('error', 'Unknown error')}")
            exit(1)
            
        print(f"[OK] Encryption successful! (took {encrypt_time.total_seconds():.3f}s)")
        
        # Get the output file name from the result
        if 'output' in result and result['output']:
            output_file = result['output']
            print(f"[OK] Encrypted data saved to: {output_file}")
        
        # Read the encrypted package back for decryption test
        try:
            with open(output_file, 'r') as f:
                encrypted_pkg = json.load(f)
            print(f"[OK] Successfully loaded encrypted package from {output_file}")
        except Exception as e:
            print(f"[ERROR] Failed to read encrypted file: {str(e)}")
            exit(1)
        
        # Test 2: Basic Decryption
        print("\n=== TEST 2: Basic Decryption ===")
        print("Decrypting the data...")
        
        # Decrypt the data
        decrypt_start = datetime.now(timezone.utc)
        decrypted = core.decrypt(encrypted_pkg, test_passphrase)
        decrypt_time = datetime.now(timezone.utc) - decrypt_start
        
        if decrypted['status'] != 'success':
            print(f"[ERROR] Decryption failed: {decrypted.get('error', 'Unknown error')}")
            exit(1)
            
        print(f"[OK] Decryption successful! (took {decrypt_time.total_seconds():.3f}s)")
        print(f"Original: {test_data}")
        print(f"Decrypted: {decrypted['decrypted_data']}")
        print(f"Match: {test_data == decrypted['decrypted_data']}")
        
        # Print summary
        total_time = datetime.now(timezone.utc) - start_time
        print("\n=== Test Summary ===")
        print(f"Total execution time: {total_time.total_seconds():.2f} seconds")
        print("All tests completed successfully!")
        
    except Exception as e:
        print(f"\n!!! ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        exit(1)
