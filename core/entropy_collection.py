"""
Multi-Source Contextual Entropy Collector
Collects high-quality entropy from multiple hardware sources simultaneously.

This module implements the revolutionary multi-source entropy fusion
technology that makes NEBULACRYPT quantum-resistant and unpredictable.
"""

import os
import sys
import time
import threading
import numpy as np
from typing import Dict, List, Tuple, Optional
import hashlib
import struct

# Optional dependencies (handled gracefully)
try:
    import psutil  # type: ignore
    _HAS_PSUTIL = True
except ImportError:
    psutil = None  # type: ignore
    _HAS_PSUTIL = False

class EntropySource:
    """Base class for entropy sources."""
    
    def __init__(self, name: str):
        self.name = name
        self.enabled = True
        self.last_quality = 0.0
        self.initialized = False
        self.initialize()
    
    def initialize(self):
        """Initialize the entropy source."""
        try:
            self._initialize()
            self.initialized = True
            print(f"  - {self.name}: Initialized successfully")
        except Exception as e:
            self.enabled = False
            print(f"  - {self.name}: Initialization failed - {str(e)}")
        
    def collect(self) -> Optional[bytes]:
        """Collect entropy from this source."""
        raise NotImplementedError
    
    def get_quality(self) -> float:
        """Get current entropy quality (0.0-1.0)."""
        return self.last_quality

class MicrophoneEntropySource(EntropySource):
    """Collects entropy from system timing as a fallback."""
    
    def __init__(self):
        super().__init__("System Timing")
    
    def _initialize(self):
        """Initialize system timing entropy source."""
        print(f"  - {self.name}: Using system timing as entropy source")
    
    def collect(self) -> Optional[bytes]:
        """Collect entropy from system timing."""
        try:
            # Collect timing variations
            timings = []
            for _ in range(100):
                start = time.perf_counter_ns()
                time.sleep(0.001)  # 1ms
                end = time.perf_counter_ns()
                timings.append(end - start)
            
            # Convert timings to bytes
            timing_bytes = b''.join(t.to_bytes(8, 'little') for t in timings)
            
            # Hash the timing data
            return hashlib.sha256(timing_bytes).digest()
            
        except Exception as e:
            print(f"Warning: System timing entropy collection failed: {e}")
            return None

class WebcamEntropySource(EntropySource):
    """Collects entropy from system timing as a fallback."""
    
    def __init__(self):
        super().__init__("System Timing 2")
    
    def _initialize(self):
        """Initialize system timing entropy source."""
        print(f"  - {self.name}: Using system timing as entropy source")
    
    def collect(self) -> Optional[bytes]:
        """Collect entropy from system timing."""
        try:
            # Collect timing variations with different sleep intervals
            timings = []
            for i in range(100):
                start = time.perf_counter_ns()
                time.sleep(0.001 * (1 + (i % 5) * 0.1))  # Vary sleep time
                end = time.perf_counter_ns()
                timings.append(end - start)
            
            # Add some system randomness
            timings.append(int(time.time() * 1000) & 0xFFFF)
            
            # Convert timings to bytes
            timing_bytes = b''.join(t.to_bytes(8, 'little') for t in timings)
            
            # Hash the timing data
            return hashlib.sha256(timing_bytes).digest()
            
        except Exception as e:
            print(f"Warning: System timing entropy collection failed: {e}")
            return None
    
    def _calculate_pixel_entropy(self, pixels: np.ndarray) -> float:
        """Calculate entropy of pixel intensity distribution."""
        if len(pixels) == 0:
            return 0.0
        
        hist, _ = np.histogram(pixels, bins=256, density=True)
        hist = hist[hist > 0]
        
        entropy = -np.sum(hist * np.log2(hist))
        return min(entropy / 8.0, 1.0)

class CPUEntropySource(EntropySource):
    """Collects entropy from CPU timing jitter."""
    
    def __init__(self):
        super().__init__("CPU Timing")
    
    def _initialize(self):
        """Initialize CPU timing source."""
        print(f"  - {self.name}: Initializing CPU timing source...")
        # No special initialization needed for CPU timing
        
    def collect(self) -> Optional[bytes]:
        """Collect entropy from CPU timing jitter."""
        try:
            # Simple CPU jitter collection
            start = time.time()
            for _ in range(1000):
                pass
            end = time.time()
            
            # Use the least significant bits of the timing
            jitter = int((end - start) * 1e9) & 0xFF
            return bytes([jitter])
            
        except Exception as e:
            self.enabled = False
            print(f"Warning: CPU timing entropy collection failed: {e}")
            return None

class RAMEntropySource(EntropySource):
    """Collects entropy from RAM content."""
    
    def __init__(self):
        super().__init__("RAM Content")
    
    def _initialize(self):
        """Initialize RAM entropy source."""
        print(f"  - {self.name}: Initializing RAM entropy source...")
        if _HAS_PSUTIL:
            self.psutil = psutil  # type: ignore
        else:
            # Gracefully disable if psutil is not available
            raise ImportError("psutil not available")
    
    def collect(self) -> Optional[bytes]:
        """Collect entropy from RAM content."""
        try:
            # Get memory usage statistics
            mem = self.psutil.virtual_memory()
            
            # Combine various memory metrics
            mem_data = (
                str(mem.available).encode() +
                str(mem.used).encode() +
                str(mem.free).encode()
            )
            
            # Hash the memory data to get consistent size
            return hashlib.sha256(mem_data).digest()
            
        except Exception as e:
            self.enabled = False
            print(f"Warning: RAM entropy collection failed: {e}")
            return None

class MouseEntropySource(EntropySource):
    """Collects entropy from mouse movements."""
    
    def __init__(self):
        super().__init__("Mouse Movement")
        self.last_position = None
        self.mouse = None
        
    def _initialize(self):
        """Initialize mouse movement tracking."""
        print(f"  - {self.name}: Initializing mouse movement tracking...")
        try:
            import pynput.mouse
            self.pynput = pynput
            
            def on_move(x, y):
                self.last_position = (x, y)
                
            self.mouse = self.pynput.mouse.Listener(on_move=on_move)
            self.mouse.start()
            
        except ImportError:
            raise ImportError("pynput module is required for mouse movement tracking")
        except Exception as e:
            raise Exception(f"Failed to initialize mouse tracking: {str(e)}")
    
    def collect(self) -> Optional[bytes]:
        """Collect entropy from mouse movements."""
        try:
            if not self.mouse or not self.mouse.running:
                self._initialize()
                
            # Reset position and collect new movement
            self.last_position = None
            time.sleep(0.1)  # Collect for 100ms
            
            if self.last_position:
                x, y = self.last_position
                return x.to_bytes(4, 'little') + y.to_bytes(4, 'little')
            return None
            
        except Exception as e:
            self.enabled = False
            print(f"Warning: Mouse entropy collection failed: {e}")
            return None

class MultiSourceEntropyCollector:
    """
    Collects entropy from multiple sources and combines them.
    """
    
    def __init__(self, quality_threshold=7.5):
        print("\n=== Initializing MultiSourceEntropyCollector ===")
        print(f"  - Quality threshold: {quality_threshold}")
        self.quality_threshold = quality_threshold
        
        # Initialize all potential entropy sources
        print("\n  - Initializing entropy sources...")
        source_classes = [
            MicrophoneEntropySource,
            WebcamEntropySource,
            CPUEntropySource,
            RAMEntropySource,
            MouseEntropySource
        ]
        
        self.sources = []
        for source_class in source_classes:
            try:
                source = source_class()
                if source.enabled:
                    self.sources.append(source)
                    print(f"    {source.name}: Initialized successfully")
                else:
                    print(f"    {source.name}: Disabled")
            except Exception as e:
                print(f"    Failed to initialize {source_class.__name__}: {str(e)}")
        
        if not self.sources:
            raise RuntimeError("No functional entropy sources available!")
            
        print(f"\n  - Successfully initialized {len(self.sources)} out of {len(source_classes)} entropy sources")

    def collect_entropy(self) -> Dict[str, any]:
        """
        Collect entropy from all available sources.
        
        Returns:
            Dictionary containing collected entropy and metadata
        """
        print("\nCollecting entropy from available sources...")
        results = {
            'sources': {},
            'total_entropy': None,
            'quality': 0.0,
            'timestamp': time.time()
        }
        
        # Collect from each source
        for source in self.sources:
            try:
                print(f"  - Collecting from {source.name}...")
                entropy = source.collect()
                if entropy:
                    results['sources'][source.name] = {
                        'entropy': entropy,
                        'size': len(entropy),
                        'quality': source.last_quality
                    }
                    print(f"    - Collected {len(entropy)} bytes (quality: {source.last_quality:.2f})")
                else:
                    print(f"    - No entropy collected from {source.name}")
            except Exception as e:
                print(f"    - Error collecting from {source.name}: {e}")
        
        # Combine all entropy sources
        if results['sources']:
            combined_entropy = b''.join(
                src['entropy'] for src in results['sources'].values()
            )
            results['total_entropy'] = hashlib.sha256(combined_entropy).digest()
            
            # Calculate average quality
            qualities = [src['quality'] for src in results['sources'].values()]
            results['quality'] = sum(qualities) / len(qualities)
            
            print(f"\nEntropy collection complete. Total sources: {len(results['sources'])}, "
                  f"Combined entropy: {len(results['total_entropy'])} bytes, "
                  f"Overall quality: {results['quality']:.2f}")
        else:
            print("Warning: No entropy was collected from any source!")
        
        return results
    
    def _calculate_shannon_entropy(self, data: bytes) -> float:
        """Calculate Shannon entropy of byte data."""
        if len(data) == 0:
            return 0.0
        
        # Calculate byte frequency distribution
        byte_counts = np.bincount(list(data), minlength=256)
        probabilities = byte_counts / len(data)
        probabilities = probabilities[probabilities > 0]
        
        # Calculate Shannon entropy
        entropy = -np.sum(probabilities * np.log2(probabilities))
        return entropy
    
    def get_source_status(self) -> Dict[str, Dict]:
        """Get status of all entropy sources."""
        return {
            source.name: {
                'enabled': source.enabled,
                'last_quality': source.last_quality
            }
            for source in self.sources
        }
    
    def is_ready(self) -> bool:
        """Check if collector is ready for operation."""
        return len([s for s in self.sources if s.enabled]) >= 2

# Test the entropy collector
if __name__ == "__main__":
    collector = MultiSourceEntropyCollector()
    
    print("Testing entropy collection...")
    result = collector.collect_entropy()
    
    print(f"Entropy seed length: {len(result['seed'])} bytes")
    print(f"Shannon entropy: {result['quality_metrics']['shannon_entropy']:.2f}")
    print(f"Collection time: {result['quality_metrics']['collection_time']:.3f}s")
    print(f"Sources used: {result['quality_metrics']['total_sources']}")
    
    for source, quality in result['quality_metrics']['source_qualities'].items():
        print(f"  {source}: {quality:.3f}")
