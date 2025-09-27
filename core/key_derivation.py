"""
Quantum-Resistant Key Derivation Function
Combines multiple entropy sources with advanced key stretching for quantum resistance.
"""

import hashlib
import hmac
import struct
import time
from typing import Dict, Optional
# Optional PyCryptodome dependencies (graceful fallback to hashlib)
try:
    from Crypto.Protocol.KDF import PBKDF2  # type: ignore
    from Crypto.Hash import SHA256, SHA3_256, BLAKE2b  # type: ignore
    _HAS_PYCRYPTODOME = True
except Exception:
    PBKDF2 = None  # type: ignore
    SHA256 = None  # type: ignore
    SHA3_256 = None  # type: ignore
    BLAKE2b = None  # type: ignore
    _HAS_PYCRYPTODOME = False

class QuantumResistantKDF:
    """
    Quantum-resistant key derivation combining multiple hash functions
    and advanced key stretching techniques.
    """
    
    def __init__(self):
        self.iteration_count = 100000  # Base iteration count
        self.adaptive_multiplier = 1.0
    
    def derive_key(self, entropy_seed: Dict, passphrase: bytes, 
                   key_length: int = 32) -> bytes:
        """
        Derive quantum-resistant encryption key.
        
        Args:
            entropy_seed: Dictionary containing entropy data and quality metrics
            passphrase: User passphrase
            key_length: Desired key length in bytes
            
        Returns:
            Derived encryption key
        """
        # Extract entropy data
        entropy_data = entropy_seed['seed']
        quality_metrics = entropy_seed.get('quality_metrics', {})
        
        # Adapt iteration count based on entropy quality
        adaptive_iterations = self._calculate_adaptive_iterations(quality_metrics)
        
        # Multi-stage key derivation for quantum resistance
        stage1_key = self._stage1_derivation(entropy_data, passphrase, adaptive_iterations)
        stage2_key = self._stage2_hardening(stage1_key, entropy_data)
        final_key = self._stage3_finalization(stage2_key, key_length)
        
        return final_key
    
    def _calculate_adaptive_iterations(self, quality_metrics: Dict) -> int:
        """Calculate adaptive iteration count based on entropy quality."""
        base_iterations = self.iteration_count
        
        # Adjust based on entropy quality
        shannon_entropy = quality_metrics.get('shannon_entropy', 7.0)
        if shannon_entropy < 6.0:
            # Low entropy - more iterations needed
            multiplier = 3.0
        elif shannon_entropy < 7.0:
            multiplier = 2.0
        else:
            # High entropy - standard iterations
            multiplier = 1.0
        
        # Adjust based on number of entropy sources
        num_sources = quality_metrics.get('total_sources', 1)
        source_bonus = min(num_sources / 5.0, 1.5)  # Max 50% bonus
        
        final_iterations = int(base_iterations * multiplier * source_bonus)
        return min(final_iterations, 1000000)  # Cap at 1M iterations
    
    def _stage1_derivation(self, entropy_data: bytes, passphrase: bytes, 
                          iterations: int) -> bytes:
        """Stage 1: Initial key derivation with multiple algorithms."""
        
        # Combine entropy and passphrase
        combined_input = entropy_data + passphrase + struct.pack('Q', int(time.time()))
        
        if _HAS_PYCRYPTODOME:
            # Apply multiple PBKDF2 variants in parallel (PyCryptodome)
            pbkdf2_sha256 = PBKDF2(
                combined_input, 
                entropy_data[:16],  # Use part of entropy as salt
                32, 
                iterations,
                hmac_hash_module=SHA256
            )
            
            pbkdf2_sha3 = PBKDF2(
                combined_input,
                entropy_data[16:32],
                32,
                iterations,
                hmac_hash_module=SHA3_256
            )
            
            # For BLAKE2b, use the digest_size parameter instead of digest_bytes
            blake2b_key = hashlib.blake2b(key=entropy_data[32:48], digest_size=32)
            blake2b_key.update(combined_input)
            pbkdf2_blake2b = blake2b_key.digest()
        else:
            # hashlib-based fallback
            salt1 = entropy_data[:16] if len(entropy_data) >= 16 else (entropy_data + b"0" * (16 - len(entropy_data)))
            salt2 = entropy_data[16:32] if len(entropy_data) >= 32 else (entropy_data + b"1" * (16))[:16]
            pbkdf2_sha256 = hashlib.pbkdf2_hmac('sha256', combined_input, salt1, iterations, dklen=32)
            # sha3_256 available in hashlib on modern Python
            pbkdf2_sha3 = hashlib.pbkdf2_hmac('sha3_256', combined_input, salt2, iterations, dklen=32)
            blake = hashlib.blake2b(combined_input, key=(entropy_data[32:48] if len(entropy_data) >= 48 else entropy_data), digest_size=32)
            pbkdf2_blake2b = blake.digest()
        
        # Combine results using XOR
        combined_key = bytearray(32)
        for i in range(32):
            combined_key[i] = pbkdf2_sha256[i] ^ pbkdf2_sha3[i] ^ pbkdf2_blake2b[i]
        
        return bytes(combined_key)
    
    def _stage2_hardening(self, stage1_key: bytes, entropy_data: bytes) -> bytes:
        """Stage 2: Additional hardening against quantum attacks."""
        
        # Apply memory-hard function (simplified scrypt-like)
        hardened_key = self._memory_hard_function(stage1_key, entropy_data)
        
        # Apply time-hard function
        time_hardened = self._time_hard_function(hardened_key)
        
        # Combine with original entropy for additional security
        final_hardened = self._entropy_mixing(time_hardened, entropy_data)
        
        return final_hardened
    
    def _stage3_finalization(self, stage2_key: bytes, key_length: int) -> bytes:
        """Stage 3: Final key expansion and conditioning."""
        
        # Key expansion using multiple hash functions
        expanded_key = bytearray()
        
        # Use different hash functions for different portions
        hash_functions = [hashlib.sha256, hashlib.sha3_256, hashlib.blake2b]
        
        counter = 0
        while len(expanded_key) < key_length:
            # Rotate through hash functions
            hash_func = hash_functions[counter % len(hash_functions)]
            
            # Hash with counter and previous key
            input_data = stage2_key + struct.pack('I', counter)
            digest = hash_func(input_data).digest()
            
            expanded_key.extend(digest)
            counter += 1
        
        # Return requested length
        return bytes(expanded_key[:key_length])
    
    def _memory_hard_function(self, key: bytes, entropy: bytes) -> bytes:
        """Memory-hard function to resist ASIC attacks."""
        
        # Initialize memory blocks
        memory_size = 1024  # 1KB blocks
        memory_blocks = []
        
        # Fill initial memory
        current = key + entropy
        for i in range(memory_size):
            current = hashlib.sha256(current + struct.pack('I', i)).digest()
            memory_blocks.append(current)
        
        # Random access phase
        result = current
        for i in range(1000):  # 1000 iterations
            # Use current result to determine memory access pattern
            index = int.from_bytes(result[:4], 'big') % memory_size
            target_block = memory_blocks[index]
            
            # Combine and hash
            result = hashlib.sha256(result + target_block).digest()
            
            # Update memory block
            memory_blocks[index] = result
        
        return result
    
    def _time_hard_function(self, key: bytes) -> bytes:
        """Time-hard function with sequential dependency."""
        
        result = key
        iterations = 10000  # Tunable based on performance requirements
        
        for i in range(iterations):
            # Sequential hashing that cannot be parallelized
            result = hashlib.sha256(result + struct.pack('I', i % 0xFFFFFFFF)).digest()
            
            # Add some bit manipulation
            result_int = int.from_bytes(result, 'big')
            # Ensure the integer stays within bounds for 256 bits (32 bytes)
            max_int = (1 << 256) - 1
            result_int = ((result_int << 1) ^ (result_int >> 1)) & max_int
            result = result_int.to_bytes(32, 'big', signed=False)
        
        return result
    
    def _entropy_mixing(self, key: bytes, entropy: bytes) -> bytes:
        """Mix key with entropy for additional randomness."""
        
        # Create multiple mixing rounds
        mixed = key
        entropy_chunks = [entropy[i:i+32] for i in range(0, len(entropy), 32)]
        
        for i, chunk in enumerate(entropy_chunks):
            if len(chunk) < 32:
                chunk = chunk + b'\x00' * (32 - len(chunk))
            
            # Different mixing strategy for each round
            if i % 3 == 0:
                # XOR mixing
                mixed = bytes(a ^ b for a, b in zip(mixed, chunk))
            elif i % 3 == 1:
                # Addition mixing
                mixed_int = int.from_bytes(mixed, 'big')
                chunk_int = int.from_bytes(chunk, 'big')
                result_int = (mixed_int + chunk_int) % (2**256)
                mixed = result_int.to_bytes(32, 'big')
            else:
                # Hash mixing
                mixed = hashlib.sha256(mixed + chunk).digest()
        
        return mixed
    
    def verify_key_strength(self, key: bytes) -> Dict[str, float]:
        """Verify the strength of derived key."""
        
        # Calculate entropy
        byte_counts = [0] * 256
        for byte in key:
            byte_counts[byte] += 1
        
        probabilities = [count / len(key) for count in byte_counts if count > 0]
        entropy = -sum(p * np.log2(p) for p in probabilities if p > 0)
        
        # Check for patterns
        pattern_score = self._check_patterns(key)
        
        # Check randomness
        randomness_score = self._check_randomness(key)
        
        return {
            'entropy': entropy,
            'max_entropy': 8.0,
            'pattern_score': pattern_score,
            'randomness_score': randomness_score,
            'overall_strength': (entropy / 8.0) * pattern_score * randomness_score
        }
    
    def _check_patterns(self, key: bytes) -> float:
        """Check for repeating patterns in key."""
        
        # Check for repeated bytes
        unique_bytes = len(set(key))
        byte_diversity = unique_bytes / min(len(key), 256)
        
        # Check for sequential patterns
        sequential_count = 0
        for i in range(len(key) - 1):
            if abs(key[i] - key[i+1]) <= 1:
                sequential_count += 1
        
        sequential_score = 1.0 - (sequential_count / (len(key) - 1))
        
        return (byte_diversity + sequential_score) / 2.0
    
    def _check_randomness(self, key: bytes) -> float:
        """Statistical randomness tests."""
        
        # Frequency test
        ones = bin(int.from_bytes(key, 'big')).count('1')
        total_bits = len(key) * 8
        frequency_score = 1.0 - abs(0.5 - (ones / total_bits)) * 2
        
        # Runs test (simplified)
        runs = 1
        for i in range(1, len(key)):
            if (key[i] > 127) != (key[i-1] > 127):
                runs += 1
        
        expected_runs = len(key) / 2
        runs_score = 1.0 - min(abs(runs - expected_runs) / expected_runs, 1.0)
        
        return (frequency_score + runs_score) / 2.0

# Import numpy for entropy calculations
import numpy as np

# Test the key derivation function
if __name__ == "__main__":
    kdf = QuantumResistantKDF()
    
    # Mock entropy seed
    entropy_seed = {
        'seed': b'high_quality_entropy_from_multiple_sources_' * 10,
        'quality_metrics': {
            'shannon_entropy': 7.8,
            'total_sources': 5,
            'collection_time': 0.15
        }
    }
    
    passphrase = b"StrongPassphrase2025!"
    
    print("Deriving quantum-resistant key...")
    start_time = time.time()
    
    key = kdf.derive_key(entropy_seed, passphrase)
    
    derivation_time = time.time() - start_time
    
    print(f"Key derived in {derivation_time:.3f} seconds")
    print(f"Key length: {len(key)} bytes")
    print(f"Key (hex): {key.hex()}")
    
    # Verify key strength
    strength = kdf.verify_key_strength(key)
    print(f"Key strength analysis:")
    for metric, value in strength.items():
        print(f"  {metric}: {value:.3f}")
