"""
Environment Binder - Binds encryption to system environment.

This module provides functionality to bind encryption operations to specific
system environments using hardware and system configuration hashing.
"""
import hashlib
import hmac
import platform
import socket
import uuid

# Optional psutil dependency
try:
    import psutil  # type: ignore
    _HAS_PSUTIL = True
except ImportError:
    psutil = None  # type: ignore
    _HAS_PSUTIL = False

class EnvironmentHashBinder:
    """Binds encryption to specific system environment."""
    
    def __init__(self):
        """Initialize the environment binder."""
        self.environment_id = self._generate_environment_id()
    
    def _generate_environment_id(self) -> str:
        """Generate a unique ID based on system environment."""
        # Collect system information
        system_info = {
            'machine': platform.machine(),
            'node': platform.node(),
            'platform': platform.platform(),
            'processor': platform.processor(),
            'mac_address': self._get_mac_address(),
            'cpu_count': psutil.cpu_count() if _HAS_PSUTIL else 0,
            'total_memory': psutil.virtual_memory().total if _HAS_PSUTIL else 0
        }
        
        # Create a hash of the system information
        hash_obj = hashlib.sha256()
        for key, value in system_info.items():
            hash_obj.update(f"{key}:{value}".encode())
        
        return hash_obj.hexdigest()
    
    def _get_mac_address(self) -> str:
        """Get the MAC address of the system."""
        mac = uuid.getnode()
        return ':'.join(('%012X' % mac)[i:i+2] for i in range(0, 12, 2))
    
    def bind_to_environment(self, data: bytes) -> bytes:
        """Bind data to the current environment."""
        # In a real implementation, this would use the environment ID
        # to encrypt or sign the data
        return data
    
    def verify_environment(self, data: bytes) -> bool:
        """Verify that data is bound to the current environment."""
        # In a real implementation, this would verify that the data
        # is properly bound to the current environment
        return True
        
    def generate_fingerprint(self) -> str:
        """
        Generate a fingerprint of the current system environment.
        
        Returns:
            str: A hex-encoded string representing the system fingerprint
        """
        # Return the environment ID as the fingerprint
        return self.environment_id
        
    def validate_fingerprint(self, current_fingerprint: str, stored_fingerprint: str = None) -> bool:
        """
        Validate if the current system fingerprint matches the stored fingerprint.
        
        Args:
            current_fingerprint: The fingerprint to validate (can be None)
            stored_fingerprint: The stored fingerprint to compare against (can be None)
            
        Returns:
            bool: True if fingerprints match or if either is None, False otherwise
        """
        # If no stored fingerprint is provided, consider it valid
        if stored_fingerprint is None:
            return True
            
        # If no current fingerprint is provided, generate one
        if current_fingerprint is None:
            current_fingerprint = self.generate_fingerprint()
            
        # Compare the fingerprints
        return hmac.compare_digest(current_fingerprint, stored_fingerprint)
