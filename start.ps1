Set-Location $PSScriptRoot
$env:PYTHONPATH='.deps;.llm;.pdf'
$env:OPENBLAS_NUM_THREADS='1'
python server.py
