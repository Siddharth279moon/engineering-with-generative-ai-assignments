Assignment 1: Detecting Scientific Conflicts with Prompting

Git repository: https://github.com/Siddharth279moon/engineering-with-generative-ai-assignments

This package contains three frozen reference answers in gold/reference/, two fixed
prompts in prompts/, six saved outputs from run primary-20261207 in
outputs/submission/, the evaluation in evaluation/, and the two-page final
report at output/pdf/report.pdf. Bibliographic details are in data/papers.json.

To run the code on Windows, install Python and Ollama, then run these commands
from the assignment1 folder in PowerShell:

python -m pip install -r requirements.txt
ollama pull qwen2.5:3b
python -m unittest -q
python -m src.experiment dry-run --model qwen2.5:3b

To collect a new run, start Ollama and choose a new run ID:

python -m src.experiment run --run-id primary-YYYYMMDD --model qwen2.5:3b

The completed run is preserved in this package. The code does not modify it.
The full raw server responses and source PDFs are excluded from this smaller
submission archive. No model weights, environment folders, or caches are included.

See TOOLS_AND_REPOSITORY.txt for the repository link and tool-use statement.
