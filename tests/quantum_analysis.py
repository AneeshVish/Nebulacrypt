"""
NEBULACRYPT Quantum Security Analysis

This script performs quantum attack simulations and security analysis
on the NEBULACRYPT encryption system.
"""

import os
import sys
import time
import json
import hashlib
import numpy as np
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Tuple, Optional

# Add parent directory to path to import core
sys.path.append(str(Path(__file__).parent.parent.parent))

# Import the correct module based on your project structure
try:
    from core.core_new import NEBULACRYPTCore
except ImportError:
    # Fallback to alternative import path if needed
    from core import NEBULACRYPTCore

class QuantumSecurityAnalyzer:
    def __init__(self, output_dir="../results/quantum_simulations"):
        """Initialize the security analyzer with output directory."""
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.results = {
            "analysis_date": datetime.utcnow().isoformat(),
            "test_cases": [],
            "quantum_resistance_verification": {}
        }
    
    def _simulate_quantum_attack(self, ciphertext: bytes, key_size: int, iterations: int = 1000) -> Dict:
        """Simulate a quantum attack using Grover's algorithm."""
        print(f"\nSimulating quantum attack on {len(ciphertext)} bytes of ciphertext...")
        
        # In a real quantum computer, Grover's algorithm would provide O(sqrt(N)) speedup
        # Here we simulate the expected behavior classically
        classical_iterations = 2 ** (key_size // 2)  # Grover's speedup
        
        # Simulate quantum parallelism by reducing the search space
        simulated_quantum_iterations = int(np.sqrt(classical_iterations))
        
        # This is a simulation - in reality, a quantum computer would perform differently
        start_time = time.time()
        
        # Simulate quantum search (this is just a placeholder for the actual quantum computation)
        for _ in range(min(iterations, simulated_quantum_iterations)):
            # In a real quantum attack, this would be a quantum operation
            pass
        
        elapsed = time.time() - start_time
        
        return {
            "key_size_bits": key_size,
            "classical_iterations_needed": classical_iterations,
            "quantum_iterations_needed": simulated_quantum_iterations,
            "time_seconds": round(elapsed, 4),
            "security_margin": self._calculate_security_margin(key_size, elapsed)
        }
    
    def _calculate_security_margin(self, key_size: int, attack_time: float) -> Dict:
        """Calculate security margins against quantum attacks."""
        # These are theoretical estimates based on current quantum computing capabilities
        quantum_safe_threshold = 256  # bits - NIST post-quantum standard
        effective_key_size = key_size / 2  # Grover's algorithm impact
        
        return {
            "effective_key_size_bits": effective_key_size,
            "quantum_safe": effective_key_size >= quantum_safe_threshold,
            "nist_post_quantum_compliant": effective_key_size >= 256,
            "estimated_qubits_required": key_size * 2,  # Rough estimate
            "estimated_quantum_operations": 2 ** (key_size // 2)
        }
    
    def run_entropy_analysis(self, sample_size: int = 1000) -> Dict:
        """Analyze the quality of entropy used in key generation."""
        print("\nRunning entropy quality analysis...")
        
        # Collect entropy samples
        nc = NEBULACRYPTCore(debug_mode=True)
        samples = [nc._get_entropy() for _ in range(sample_size)]
        
        # Analyze entropy quality
        quality_scores = [s['quality'] for s in samples]
        avg_quality = sum(quality_scores) / len(quality_scores)
        
        return {
            "samples_analyzed": sample_size,
            "avg_entropy_quality": round(avg_quality, 4),
            "min_entropy_quality": round(min(quality_scores), 4),
            "max_entropy_quality": round(max(quality_scores), 4),
            "entropy_sources": samples[0]['sources'] if samples else []
        }
    
    def run_quantum_resistance_test(self, key_sizes: List[int] = [128, 192, 256, 512]) -> Dict:
        """Test resistance against quantum attacks for different key sizes."""
        print("\n=== Quantum Resistance Analysis ===")
        
        results = {}
        for size in key_sizes:
            print(f"\nTesting key size: {size} bits")
            
            # Generate test data
            test_data = os.urandom(1024)  # 1KB test data
            
            # Run quantum attack simulation
            attack_result = self._simulate_quantum_attack(test_data, size)
            results[f"{size}_bit"] = attack_result
            
            print(f"  - Security margin: {'✅' if attack_result['security_margin']['quantum_safe'] else '❌'}")
            print(f"  - Effective key size: {attack_result['security_margin']['effective_key_size_bits']} bits")
        
        self.results["quantum_resistance_verification"] = results
        return results
    
    def save_results(self, filename: str = "quantum_analysis.json") -> Path:
        """Save analysis results to a JSON file."""
        output_path = self.output_dir / filename
        with open(output_path, 'w') as f:
            json.dump(self.results, f, indent=2)
        print(f"\nAnalysis results saved to: {output_path}")
        return output_path

if __name__ == "__main__":
    # Initialize analyzer
    analyzer = QuantumSecurityAnalyzer()
    
    # Run entropy analysis
    entropy_results = analyzer.run_entropy_analysis()
    analyzer.results["entropy_analysis"] = entropy_results
    
    # Run quantum resistance tests
    quantum_results = analyzer.run_quantum_resistance_test()
    
    # Save comprehensive results
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    analyzer.save_results(f"quantum_analysis_{timestamp}.json")
