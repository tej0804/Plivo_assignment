"""
Measure latency of the simple PII detector model.
"""
import json
import time
import statistics
from src.simple_model import EnhancedPIIDetector


def measure_latency(input_file: str, runs: int = 50):
    """Measure latency on input file."""
    detector = EnhancedPIIDetector()
    
    # Load data
    data = []
    with open(input_file, 'r', encoding='utf-8') as f:
        for line in f:
            if line.strip():
                data.append(json.loads(line))
    
    latencies = []
    
    # Warm up
    for item in data[:5]:
        detector.detect(item['text'])
    
    # Measure
    for run in range(runs):
        for item in data:
            start = time.perf_counter()
            detector.detect(item['text'])
            end = time.perf_counter()
            latencies.append((end - start) * 1000)  # Convert to ms
    
    # Sort to get percentiles
    latencies.sort()
    
    p50_idx = int(len(latencies) * 0.50)
    p95_idx = int(len(latencies) * 0.95)
    p99_idx = int(len(latencies) * 0.99)
    
    print(f"Measured latency over {len(latencies)} runs:")
    print(f"Mean: {statistics.mean(latencies):.2f} ms")
    print(f"Median (p50): {statistics.median(latencies):.2f} ms")
    print(f"P95: {latencies[p95_idx]:.2f} ms")
    print(f"P99: {latencies[p99_idx]:.2f} ms")
    print(f"Min: {min(latencies):.2f} ms")
    print(f"Max: {max(latencies):.2f} ms")


if __name__ == '__main__':
    import sys
    
    input_file = sys.argv[1] if len(sys.argv) > 1 else 'data/dev.jsonl'
    runs = int(sys.argv[2]) if len(sys.argv) > 2 else 50
    
    measure_latency(input_file, runs)
