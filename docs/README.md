# NEBULACRYPT Release Package

This folder contains a ready-to-share, demo-friendly distribution of NEBULACRYPT: a context-aware evolving encryption system.

## Quick Start (Windows, PowerShell)

1) Activate the virtual environment

```
.\nebulaenv\Scripts\Activate.ps1
```

2) Install minimal dependencies (already present in your project)

```
pip install -r requirements.txt
```

3) Encrypt some text and decrypt it back

```
python -m core.cli encrypt -t "Hello NEBULACRYPT" -p "test123" -o demo.nebulacrypt --debug
python -m core.cli decrypt -i demo.nebulacrypt -p "test123" -o demo.dec --debug
Get-Content -Raw -Encoding UTF8 .\demo.dec
```

Notes:
- `--debug` bypasses time-lock and environment binding for smooth demos.
- Omit `--debug` in real scenarios to enforce security policies.

## CLI Usage

- Encrypt a text message
```
python -m core.cli encrypt -t "secret" -p "StrongPass!" -o out.nebulacrypt --debug
```

- Encrypt a file
```
python -m core.cli encrypt -i path\to\file.bin -p "StrongPass!" -o out.nebulacrypt --debug
```

- Decrypt a package
```
python -m core.cli decrypt -i out.nebulacrypt -p "StrongPass!" -o decrypted.out --debug
```

- Time-lock example (1 hour)
```
python -m core.cli encrypt -t "time locked" -p "StrongPass!" --timelock 3600 -o locked.nebulacrypt
```

## Architecture Diagram

An architecture PlantUML diagram is provided at:
- `release/ARCHITECTURE.puml`

You can render it with any PlantUML tool or online viewer.

## Benchmark & Security Analysis (for Research Paper)

Performance benchmarks and quantum/security analysis are already available in the test suite.

1) Generate results
```
# Performance
cd core_test\performance
python benchmark.py

# Security (simple deterministic analysis)
cd ..
python quantum_analysis_simple.py
```

2) Aggregate publication-ready tables/graphs
```
# From project root
python release\tools\aggregate_results.py
```

Outputs (created under `release/results/`):
- `benchmark_summary.csv` – consolidated performance metrics
- `benchmark_summary.md` – publication-ready table
- `quantum_summary.md` – quantum resistance & entropy analysis summary
- `bench_throughput.png` – (optional) throughput chart if `matplotlib` is available

## What’s Included

- `core/` – the library with:
  - `core_new.py` – main controller (`NEBULACRYPTCore`)
  - `ai_cipher_engine.py` – AI/GA evolving cipher (invertible pipeline)
  - `entropy_collection.py` – multi-source entropy (degrades gracefully)
  - `key_derivation.py` – quantum-resistant KDF with stdlib fallback
  - `environment_binder.py`, `timelock_manager.py` – contextual security
  - `output_handler.py`, `zero_knowledge_validator.py`
- `core/cli.py` – simple CLI for encryption/decryption
- `core_test/` – performance and security test suites
- `release/tools/aggregate_results.py` – converts raw JSONs to tables/plots
- `release/ARCHITECTURE.puml` – system architecture diagram

## Packaging Your Release

Optionally zip the project for distribution:
```
Compress-Archive -Path .\core, .\release, .\requirements.txt -DestinationPath NEBULACRYPT_release.zip -Force
```

## Reproducibility

- Deterministic KDF metadata (salt, iterations, context) is stored in each `.nebulacrypt` package.
- The cipher pipeline has invertible steps (`_apply_bit_permutation`, `_mix_columns` with exact inverse) ensuring correct round-trip.

## Support

If you need a PDF/PNG of the architecture or customized tables for the paper, run the aggregator or let us know and we’ll generate them.
