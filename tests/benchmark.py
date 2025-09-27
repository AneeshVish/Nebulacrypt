"""
NEBULACRYPT Performance Benchmarking Suite

This script performs comprehensive performance testing of the NEBULACRYPT
encryption system across various configurations and data sizes.
"""

import os
import sys
import time
import json
import random
import string
import platform
import psutil
import numpy as np
import argparse
from datetime import datetime
from pathlib import Path

# Add parent directory to path to import core
sys.path.append(str(Path(__file__).parent.parent.parent))

# Import the correct module based on your project structure
try:
    from core.core_new import NEBULACRYPTCore
except ImportError:
    # Fallback to alternative import path if needed
    from core import NEBULACRYPTCore

class PerformanceBenchmark:
    def __init__(self, output_dir="../results/benchmarks"):
        """Initialize the benchmark with output directory."""
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.results = {
            "system_info": self._get_system_info(),
            "test_cases": [],
            "timestamp": datetime.utcnow().isoformat(),
            "version": "1.0"
        }
    
    def _get_system_info(self):
        """Collect system information for the benchmark."""
        return {
            "platform": platform.platform(),
            "processor": platform.processor(),
            "python_version": platform.python_version(),
            "cpu_count": psutil.cpu_count(),
            "total_memory_gb": round(psutil.virtual_memory().total / (1024**3), 2),
            "available_memory_gb": round(psutil.virtual_memory().available / (1024**3), 2)
        }
    
    def _generate_test_data(self, size_mb):
        """Generate random test data of specified size in MB."""
        size_bytes = size_mb * 1024 * 1024
        return ''.join(random.choices(string.ascii_letters + string.digits, k=size_bytes)).encode()
    
    def run_benchmark(self, test_cases):
        """Run benchmark with the given test cases."""
        print("\n=== NEBULACRYPT Performance Benchmark ===")
        print(f"System: {self.results['system_info']['platform']}")
        print(f"CPU: {self.results['system_info']['processor']}")
        print(f"Memory: {self.results['system_info']['total_memory_gb']} GB\n")
        
        for i, test_case in enumerate(test_cases, 1):
            print(f"\nTest Case {i}/{len(test_cases)}: {test_case['name']}")
            print("-" * 50)
            
            # Generate test data
            data = self._generate_test_data(test_case['size_mb'])
            print(f"Testing with {test_case['size_mb']}MB of data...")
            
            # Initialize NEBULACRYPT core
            nc = NEBULACRYPTCore(debug_mode=True)
            
            # Run encryption test
            enc_start = time.time()
            enc_result = nc.encrypt(
                data=data,
                passphrase="benchmark_password",
                timelock_window=0,
                output_format='json'
            )
            enc_time = time.time() - enc_start

            if enc_result.get('status') != 'success':
                print(f"Encryption failed: {enc_result.get('error', 'Unknown error')}")
                # Record failure and continue
                self.results['test_cases'].append({
                    "test_id": f"test_{i:03d}",
                    "name": test_case['name'],
                    "data_size_mb": test_case['size_mb'],
                    "encryption_time_sec": round(enc_time, 4),
                    "decryption_time_sec": None,
                    "throughput_enc_mb_s": None,
                    "throughput_dec_mb_s": None,
                    "error": enc_result.get('error', 'Unknown error'),
                    "timestamp": datetime.utcnow().isoformat()
                })
                continue
            
            # Run decryption test
            try:
                package = json.loads(enc_result['output'])
            except Exception as e:
                print(f"Failed to parse encryption output: {e}")
                package = None

            dec_time = None
            if package:
                dec_start = time.time()
                dec_result = nc.decrypt(
                    encrypted_package=package,
                    passphrase="benchmark_password"
                )
                dec_time = time.time() - dec_start
                if dec_result.get('status') != 'success':
                    print(f"Decryption failed: {dec_result.get('error', 'Unknown error')}")
            
            # Calculate metrics
            throughput_enc = (test_case['size_mb'] / enc_time) if enc_time > 0 else float('inf')
            throughput_dec = (test_case['size_mb'] / dec_time) if dec_time > 0 else float('inf')
            
            # Store results
            result = {
                "test_id": f"test_{i:03d}",
                "name": test_case['name'],
                "data_size_mb": test_case['size_mb'],
                "encryption_time_sec": round(enc_time, 4),
                "decryption_time_sec": round(dec_time, 4),
                "throughput_enc_mb_s": round(throughput_enc, 2),
                "throughput_dec_mb_s": round(throughput_dec, 2),
                "timestamp": datetime.utcnow().isoformat()
            }
            
            self.results['test_cases'].append(result)
            
            # Print summary
            print(f"Encryption: {result['encryption_time_sec']:.2f}s "
                  f"({result['throughput_enc_mb_s']:.2f} MB/s)")
            print(f"Decryption: {result['decryption_time_sec']:.2f}s "
                  f"({result['throughput_dec_mb_s']:.2f} MB/s)")
    
    def save_results(self, filename="benchmark_results.json"):
        """Save benchmark results to a JSON file."""
        output_path = self.output_dir / filename
        with open(output_path, 'w') as f:
            json.dump(self.results, f, indent=2)
        print(f"\nBenchmark results saved to: {output_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="NEBULACRYPT Performance Benchmark")
    parser.add_argument("--quick", action="store_true", help="Run a quick benchmark (small sizes)")
    parser.add_argument("--sizes", type=str, help="Comma-separated sizes in MB, e.g., 1,5,10")
    args = parser.parse_args()

    if args.sizes:
        sizes = []
        for s in args.sizes.split(','):
            try:
                sizes.append(int(s.strip()))
            except Exception:
                pass
        if not sizes:
            sizes = [1, 5]
    elif args.quick:
        sizes = [1, 5]
    else:
        sizes = [1, 10, 100, 500]

    # Build test cases
    test_cases = [{"name": f"Data ({mb}MB)", "size_mb": mb} for mb in sizes]

    # Run benchmark
    benchmark = PerformanceBenchmark()
    benchmark.run_benchmark(test_cases)

    # Save results
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    benchmark.save_results(f"benchmark_{timestamp}.json")
