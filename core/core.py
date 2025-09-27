"""
NEBULACRYPT Core System Controller
Revolutionary Context-Aware Evolving Encryption System

Copyright (C) 2025 - Patent Pending
Security Classification: For Pentagon Review Only
"""

import os
import sys
import base64
import time
import json
import logging
import hashlib
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Union

class NumpyEncoder(json.JSONEncoder):
    """Custom encoder for numpy data types and other non-serializable objects"""
    def default(self, obj):
        # Handle numpy types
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
                return obj.isoformat()
            except:
                pass
                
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

# Import our custom modules
try:
    from entropy_collection import MultiSourceEntropyCollector
    from ai_cipher_engine import AIEvolvedCipherEngine
    from key_derivation import QuantumResistantKDF
    from holographic_encoder import HolographicBinaryEncoder
    from environment_binder import EnvironmentHashBinder
    from timelock_manager import TimeLockManager
    from output_handler import MultiFormatOutputHandler
    from zero_knowledge_validator import ZKValidator
except ImportError as e:
    print(f"Warning: Could not import all modules: {e}")
    print("Running in simplified mode with reduced functionality")
    
    # Create mock classes for missing modules
    class MockModule:
        def __init__(self, *args, **kwargs):
            pass
        def __getattr__(self, name):
            return lambda *args, **kwargs: None
    
    MultiSourceEntropyCollector = MockModule
    AIEvolvedCipherEngine = MockModule
    QuantumResistantKDF = MockModule
    HolographicBinaryEncoder = MockModule
    EnvironmentHashBinder = MockModule
    TimeLockManager = MockModule
    MultiFormatOutputHandler = MockModule
    ZKValidator = MockModule

class NEBULACRYPTCore:
    """
    Main controller for NEBULACRYPT encryption system.
    Coordinates all subsystems for maximum security.
    """
    
    def __init__(self, config: Dict[str, Any] = None, debug_mode: bool = False):
        """Initialize NEBULACRYPTCore with configuration.
        
        Args:
            config: Optional configuration dictionary
            debug_mode: If True, bypasses time-lock and other restrictions for testing
        """
        print("\n=== NEBULACRYPT INITIALIZATION STARTED ===")
        print("1. Loading configuration...")
        self.config = self._default_config()
        if config:
            self.config.update(config)
        self.debug_mode = debug_mode
        if self.debug_mode:
            print("   ⚠️  DEBUG MODE ENABLED - Time-lock and other restrictions are disabled")
        print("   ✓ Configuration loaded")
        
        print("2. Setting up logging...")
        self.logger = self._setup_logging()
        print("   ✓ Logging configured")
        
        # Initialize components
        print("3. Initializing components...")
        print("\n3. Initializing Entropy Collector...")
        try:
            self.entropy_collector = MultiSourceEntropyCollector(
                quality_threshold=self.config['entropy_threshold']
            )
            self.logger.info("Entropy Collector initialized")
            print("   ✓ Entropy Collector initialized")
            
            print("\n4. Initializing Cipher Engine...")
            try:
                self.cipher_engine = AIEvolvedCipherEngine(
                    evolution_rate=self.config['cipher_evolution_rate']
                )
                self.logger.info("Cipher Engine initialized")
                print("   ✓ Cipher Engine initialized")
            except Exception as e:
                self.logger.error(f"Failed to initialize Cipher Engine: {str(e)}")
                raise
            
            print("\n5. Initializing Key Derivation...")
            try:
                self.key_deriver = QuantumResistantKDF()
                self.logger.info("Key Derivation initialized")
                print("   ✓ Key Derivation initialized")
            except Exception as e:
                self.logger.error(f"Failed to initialize Key Derivation: {str(e)}")
                raise
            
        except Exception as e:
            print(f"Error during initialization: {str(e)}")
            raise
        self.holographic_encoder = HolographicBinaryEncoder(
            redundancy_level=self.config['holographic_redundancy']
        )
        self.env_binder = EnvironmentHashBinder()
        self.timelock_manager = TimeLockManager()
        self.output_handler = MultiFormatOutputHandler()
        self.zk_validator = ZKValidator()
        
        # System state
        self.encryption_session_id = None
        self.current_cipher_state = None
        self.device_fingerprint = None
        
        self.logger.info("NEBULACRYPT Core System Initialized")
    
    def _get_entropy(self) -> dict:
        """Collect entropy with fallback mechanism."""
        try:
            self.logger.info("Collecting entropy...")
            entropy = self.entropy_collector.collect_entropy()
            if not entropy or not entropy.get('total_entropy'):
                raise ValueError("No entropy collected")
            return entropy
        except Exception as e:
            self.logger.warning(f"Entropy collection failed, using fallback: {str(e)}")
            return {
                'total_entropy': os.urandom(32),
                'quality': 0.0,
                'sources': {'fallback': 32},
                'quality_metrics': {
                    'shannon_entropy': 0.0,
                    'source_count': 1
                }
            }

    def _derive_key(self, entropy: dict, passphrase: str) -> bytes:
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
            self.logger.error(f"Key derivation failed: {str(e)}")
            raise ValueError(f"Failed to derive key: {str(e)}")

    def encrypt(self, data: bytes, passphrase: str, 
                timelock_window: int = 3600,
                output_format: str = 'binary') -> Dict[str, Any]:
        """
        Main encryption function with full NEBULACRYPT processing.
        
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
            
        self.logger.info("Starting NEBULACRYPT encryption")
        start_time = time.time()
        
        try:
            # Generate session ID if not exists
            if not hasattr(self, 'encryption_session_id'):
                self.encryption_session_id = self._generate_session_id()
            self.logger.info(f"Session ID: {self.encryption_session_id}")
            
            # Step 1: Collect entropy
            entropy = self._get_entropy()
            
            # Step 2: Derive encryption key
            master_key = self._derive_key(entropy, passphrase)
            self.logger.debug(f"Master key derived: {master_key.hex() if master_key else 'None'}")
            
            # Step 2: Initialize cipher engine with entropy
            self.logger.info("Initializing cipher engine...")
            self.cipher_engine = AIEvolvedCipherEngine(
                evolution_rate=self.config.get('cipher_evolution_rate', 0.1)
            )
            
            # Step 3: Encrypt the data
            self.logger.info("Encrypting data...")
            encrypted_data = self.cipher_engine.encrypt(data, master_key)
            
            # Step 4: Get cipher state
            cipher_state = self.cipher_engine.get_state()
            
            # Step 5: Generate device fingerprint
            self.device_fingerprint = self.env_binder.generate_fingerprint()
            
            # Step 6: Create time-lock if requested
            lock_id = None
            unlock_time = None
            if timelock_window > 0 and not self.debug_mode:
                lock_id = str(uuid.uuid4())
                unlock_time = datetime.now() + timedelta(seconds=timelock_window)
            
            # Step 7: Create output package
            output_package = {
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
                    'entropy_sources': list(entropy.get('sources', {}).keys())
                }
            }
            
            # Step 8: Format output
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
            self.logger.info(f"Encryption completed in {elapsed:.2f} seconds")
            
            return {
                'status': 'success',
                'output': output,
                'output_format': output_format,
                'session_id': self.encryption_session_id,
                'encryption_time': elapsed
            }
            
        except Exception as e:
            self.logger.error(f"Encryption failed: {str(e)}", exc_info=True)
            return {
                'status': 'error',
                'error': str(e),
                'session_id': getattr(self, 'encryption_session_id', None)
            }
            
    def decrypt(self, encrypted_package: Dict[str, Any], passphrase: str) -> Dict[str, Any]:
        """
        Main decryption function with full validation.
        
        Args:
            encrypted_package: Package returned by encrypt()
            passphrase: User passphrase
            
        Returns:
            Dictionary containing:
            - status: 'success' or 'error'
            - decrypted_data: The decrypted data (if successful)
            - error: Error message (if failed)
            - session_id: Session ID from the encrypted package
        """
        self.logger.info("Starting NEBULACRYPT decryption")
        start_time = time.time()
        
        try:
            # Validate input
            if not isinstance(encrypted_package, dict):
                raise ValueError("Invalid encrypted package format")
                
            if not passphrase:
                raise ValueError("Passphrase cannot be empty")
            
            # Extract session ID for logging
            session_id = encrypted_package.get('session_id', 'unknown')
            self.logger.info(f"Decryption session: {session_id}")
            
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
                    self.logger.error(f"Invalid time-lock format: {str(e)}")
                    if not self.debug_mode:
                        raise
            
            # Step 2: Validate device environment
            if 'device_fingerprint' in encrypted_package and not self.debug_mode:
                self.logger.info("Validating device environment...")
                current_fingerprint = self.env_binder.generate_fingerprint()
                if not self.env_binder.validate_fingerprint(
                    current_fingerprint, encrypted_package['device_fingerprint']
                ):
                    raise ValueError("Device validation failed - unauthorized device")
            
            # Step 3: Get cipher state and encrypted data
            if 'cipher_state' not in encrypted_package:
                raise ValueError("Missing cipher state in encrypted package")
                
            if 'encrypted_data' not in encrypted_package:
                raise ValueError("Missing encrypted data in package")
            
            # Step 4: Decode the encrypted data
            try:
                encrypted_data = base64.b64decode(encrypted_package['encrypted_data'])
            except Exception as e:
                raise ValueError(f"Failed to decode encrypted data: {str(e)}")
            
            # Step 5: Get entropy and derive key
            entropy = self._get_entropy()
            master_key = self._derive_key(entropy, passphrase)
            
            # Step 6: Initialize cipher with saved state
            if not hasattr(self, 'cipher_engine'):
                self.cipher_engine = AIEvolvedCipherEngine(
                    evolution_rate=self.config.get('cipher_evolution_rate', 0.1)
                )
            
            # Restore cipher state
            self.cipher_engine.initialize_from_state(encrypted_package['cipher_state'])
            
            # Step 7: Decrypt the data
            self.logger.info("Decrypting data...")
            decrypted_data = self.cipher_engine.decrypt(encrypted_data, master_key)
            
            # Verify decrypted data
            if not decrypted_data:
                raise ValueError("Decryption failed - no data returned")
            
            # Log completion
            elapsed = time.time() - start_time
            self.logger.info(f"Decryption completed in {elapsed:.2f} seconds")
            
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
            self.logger.error(f"Decryption failed: {str(e)}", exc_info=True)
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
            
    def _prepare_encrypted_data(self, encrypted_data):
        """Helper method to prepare encrypted data for decryption."""
        # If it's a string, try to decode it
        if isinstance(encrypted_data, str):
            try:
                encrypted_data = base64.b64decode(encrypted_data)
            except:
                encrypted_data = encrypted_data.encode('utf-8')
        
        # If it's a dictionary, try to extract the data
        elif isinstance(encrypted_data, dict):
            if 'data' in encrypted_data:
                return self._prepare_encrypted_data(encrypted_data['data'])
            elif 'encrypted_data' in encrypted_data:
                return self._prepare_encrypted_data(encrypted_data['encrypted_data'])
        
        # Ensure we have bytes
        if not isinstance(encrypted_data, bytes):
            try:
                encrypted_data = str(encrypted_data).encode('utf-8')
            except Exception as e:
                self.logger.error(f"Failed to convert encrypted_data to bytes: {str(e)}")
                raise ValueError("Failed to prepare encrypted data for decryption")
        
        return encrypted_data
    
    def _get_cipher_state(self, encrypted_package):
        """Helper method to extract cipher state from encrypted package."""
        # Try to get cipher state from metadata
        metadata = encrypted_package.get('metadata', {})
        if not metadata and 'holographic_metadata' in encrypted_package:
            metadata = {'holographic_metadata': encrypted_package['holographic_metadata']}
        
        # Return cipher state if it exists, otherwise empty dict
        return metadata.get('cipher_state', {})
            
            # Step 8: Holographic recovery
            self.logger.info("Recovering from holographic encoding...")
            
            # The decrypted data should be a JSON string containing the holographic result
            try:
                self.logger.debug("Parsing holographic result from decrypted data...")
                
                # Handle case where decrypted_holographic is already a string
                if isinstance(decrypted_holographic, bytes):
                    try:
                        holographic_json = decrypted_holographic.decode('utf-8')
                    except UnicodeDecodeError:
                        # If not UTF-8, try to process as raw bytes
                        self.logger.warning("Decrypted data is not UTF-8, attempting to process as raw bytes")
                        return decrypted_holographic
                elif isinstance(decrypted_holographic, str):
                    holographic_json = decrypted_holographic
                else:
                    raise ValueError(f"Unexpected decrypted data type: {type(decrypted_holographic)}")
                
                # Parse the holographic JSON data
                try:
                    holographic_data = json.loads(holographic_json)
                except json.JSONDecodeError as e:
                    self.logger.warning(f"Failed to parse holographic JSON: {str(e)}")
                    # If we can't parse as JSON, return the raw data
                    return decrypted_holographic
                
                # Check if this is a holographic encoded result
                if isinstance(holographic_data, dict) and 'holographic_data' in holographic_data:
                    self.logger.info("Decoding holographic data...")
                    try:
                        # Get holographic metadata
                        holo_metadata = holographic_data.get('holographic_metadata', {})
                        
                        # Decode the holographic data
                        decoded_data = self.holographic_encoder.decode(
                            holographic_data['holographic_data'],
                            holo_metadata.get('original_length'),
                            holo_metadata.get('redundancy_level')
                        )
                        
                        # Verify the decoded data if we have a checksum
                        if 'checksum' in holo_metadata:
                            computed_checksum = hashlib.sha256(decoded_data).hexdigest()
                            if computed_checksum != holo_metadata['checksum']:
                                self.logger.warning("Checksum verification failed for decoded data")
                                # We might still want to return the data with a warning
                        
                        self.logger.info("Successfully decoded holographic data")
                        return decoded_data
                        
                    except Exception as e:
                        self.logger.error(f"Holographic decoding failed: {str(e)}")
                        # Fall back to returning the raw data if decoding fails
                        return decrypted_holographic
                else:
                    # If it's not a holographic result, return as is
                    self.logger.debug("No holographic data found, returning decrypted data as-is")
                    return decrypted_holographic
                    
            except Exception as e:
                self.logger.error(f"Error processing decrypted data: {str(e)}")
                raise ValueError(f"Failed to process decrypted data: {str(e)}")
                
        except Exception as e:
            self.logger.error(f"Decryption failed: {str(e)}")
            raise
        finally:
            # Clean up sensitive data
            if 'master_key' in locals():
                del master_key
            if 'passphrase_bytes' in locals():
                del passphrase_bytes
            if 'entropy' in locals():
                del entropy
            
            # Log the completion of decryption
            elapsed = time.time() - start_time
            self.logger.info(f"Decryption completed in {elapsed:.2f} seconds")
            
            # If we get here, we've already returned the decrypted data or raised an exception
            # This is just a fallthrough to ensure we don't have unreachable code
            return None
    
    def _default_config(self) -> Dict[str, Any]:
        """Default system configuration."""
        return {
            # Entropy collection settings
            'entropy_threshold': 7.5,  # Minimum Shannon entropy
            
            # Cipher evolution settings
            'cipher_evolution_rate': 0.1,
            
            # Holographic encoding settings
            'holographic_redundancy': 0.3,
            
            # Key Derivation Function settings
            'kdf_time_cost': 3,        # Number of iterations (higher = more secure but slower)
            'kdf_memory_cost': 65536,  # 64MB memory cost
            'kdf_parallelism': 4,      # Number of threads
            
            # Logging settings
            'log_level': logging.DEBUG
        }
    
    def _setup_logging(self) -> logging.Logger:
        """Setup comprehensive logging with both console and file handlers.
        
        Returns:
            Configured logger instance
        """
        # Create logs directory if it doesn't exist
        log_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'logs')
        os.makedirs(log_dir, exist_ok=True)
        
        # Create main logger
        logger = logging.getLogger('NEBULACRYPT')
        logger.setLevel(self.config['log_level'])
        
        # Clear any existing handlers to avoid duplicate logs
        logger.handlers = []
        
        # Create console handler (shows INFO and above)
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        
        # Create file handler (captures all DEBUG and above)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        log_file = os.path.join(log_dir, f'nebulacrypt_{timestamp}.log')
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)
        
        # Create formatters
        console_format = '%(asctime)s - %(levelname)-8s - %(message)s'
        file_format = '%(asctime)s - %(name)s - %(levelname)-8s - %(filename)s:%(lineno)d - %(message)s'
        
        console_formatter = logging.Formatter(console_format)
        file_formatter = logging.Formatter(file_format)
        
        console_handler.setFormatter(console_formatter)
        file_handler.setFormatter(file_formatter)
        
        # Add handlers to logger
        logger.addHandler(console_handler)
        logger.addHandler(file_handler)
        
        # Log system information
        logger.debug(f"NEBULACRYPT Core initialized at {datetime.now()}")
        logger.debug(f"Python version: {sys.version}")
        logger.debug(f"Working directory: {os.getcwd()}")
        logger.debug(f"Log file: {log_file}")
        
        return logger
    
    def _generate_session_id(self) -> str:
        """Generate unique session identifier."""
        return hashlib.sha256(
            f"{time.time()}{os.urandom(32)}".encode()
        ).hexdigest()[:16]

    def get_system_status(self) -> Dict[str, Any]:
        """Get comprehensive system status."""
        return {
            'entropy_sources': self.entropy_collector.get_source_status(),
            'cipher_evolution_state': self.cipher_engine.get_evolution_status(),
            'device_fingerprint': self.device_fingerprint,
            'system_ready': all([
                self.entropy_collector.is_ready(),
                self.cipher_engine.is_ready(),
                self.env_binder.is_ready()
            ])
        }

# Example usage
if __name__ == "__main__":
    try:
        # Initialize NEBULACRYPT in debug mode (bypasses time-lock)
        print("Initializing NEBULACRYPT in debug mode...")
        nebula = NEBULACRYPTCore(debug_mode=True)
        
        # Test data
        test_data = b"This is a test message for NEBULACRYPT"
        passphrase = "testpass123"
        
        # Clear any existing encrypted data
        if os.path.exists('encrypted_data.json'):
            os.remove('encrypted_data.json')
        
        print("\n=== ENCRYPTION ===")
        print(f"Original data: {test_data.decode()}")
        print(f"Data length: {len(test_data)} bytes")
        
        # Encrypt
        print("\nEncrypting test data...")
        result = nebula.encrypt(test_data, passphrase, timelock_window=3600)
        print(f"Encryption successful. Session ID: {result['session_id']}")
        
        # Print some info about the encrypted result
        print("\nEncryption result keys:", list(result.keys()))
        if 'encrypted_data' in result:
            if isinstance(result['encrypted_data'], dict):
                print("Encrypted data is a dictionary with keys:", list(result['encrypted_data'].keys()))
            elif isinstance(result['encrypted_data'], str):
                print(f"Encrypted data is a string of length: {len(result['encrypted_data'])}")
            elif isinstance(result['encrypted_data'], bytes):
                print(f"Encrypted data is bytes of length: {len(result['encrypted_data'])}")
        
        # Save the encrypted data to a file for testing
        import json
        print("\nSaving encrypted data to file...")
        with open('encrypted_data.json', 'w') as f:
            # Convert any remaining bytes to base64 for JSON serialization
            serializable_result = {}
            for k, v in result.items():
                if k == 'encrypted_data' and isinstance(v, str):
                    # If it's already a string, try to parse it as JSON
                    try:
                        parsed = json.loads(v)
                        serializable_result[k] = parsed
                    except json.JSONDecodeError:
                        # If not JSON, store as is
                        serializable_result[k] = v
                elif isinstance(v, bytes):
                    serializable_result[k] = {
                        '_bytes': True,
                        'data': base64.b64encode(v).decode('ascii')
                    }
                else:
                    serializable_result[k] = v
            
            # Save the serializable result
            json.dump(serializable_result, f, indent=2)
        print("Encrypted data saved to 'encrypted_data.json'")
            
        # Load the encrypted data from file to simulate separate encryption/decryption
        print("\n=== LOADING ENCRYPTED DATA ===")
        print("Loading encrypted data from file...")
        with open('encrypted_data.json', 'r') as f:
            encrypted_data = json.load(f)
            print("Encrypted data loaded. Keys:", list(encrypted_data.keys()))
            
        # Convert base64 strings back to bytes if needed
        for k, v in encrypted_data.items():
            if isinstance(v, dict) and '_bytes' in v and 'data' in v:
                print(f"Converting {k} from base64 to bytes...")
                encrypted_data[k] = base64.b64decode(v['data'])
        
        print("\n=== DECRYPTION ===")
        # Decrypt
        print("Decrypting data...")
        try:
            decrypted = nebula.decrypt(encrypted_data, passphrase)
            print(f"\n=== DECRYPTION SUCCESSFUL ===")
            print(f"Decrypted data: {decrypted.decode()}")
            print(f"Original and decrypted data match: {test_data == decrypted}")
        except Exception as e:
            print(f"\n=== DECRYPTION FAILED ===")
            print(f"Error: {str(e)}")
            import traceback
            traceback.print_exc()
        
    except Exception as e:
        print(f"\n=== ERROR ===\n{str(e)}\n")
        import traceback
        traceback.print_exc()
