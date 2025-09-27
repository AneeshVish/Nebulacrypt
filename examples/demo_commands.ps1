# NEBULACRYPT demo commands (PowerShell)
# 1) Activate venv (adjust path if needed)
. ..\..\nebulaenv\Scripts\Activate.ps1

# 2) Encrypt text and decrypt it back (debug bypasses timelock/env binding)
python -m core.cli encrypt -t "Hello NEBULACRYPT" -p "test123" -o demo.nebulacrypt --debug
python -m core.cli decrypt -i demo.nebulacrypt -p "test123" -o demo.dec --debug
Get-Content -Raw -Encoding UTF8 .\demo.dec

# 3) Timelock example (1 hour)
python -m core.cli encrypt -t "time locked" -p "StrongPass!" --timelock 3600 -o locked.nebulacrypt

# 4) Run performance benchmarks
cd ..\..\core_test\performance
python benchmark.py
cd ..\..

# 5) Run simple quantum/security analysis
python core_test\quantum_analysis_simple.py

# 6) Aggregate results into release/results
python release\tools\aggregate_results.py

# 7) View outputs
Get-ChildItem release\results
