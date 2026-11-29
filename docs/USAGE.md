# Usage
Run from the repository root using a fresh private database:
```sh
python -m orchestration.cli --db demo.sqlite3 plan "Draft a fictional project plan"
python -m orchestration.cli --db demo.sqlite3 run --provider mock --limit 6
python -m orchestration.cli --db demo.sqlite3 status
```
Mock output is simulated, not AI-generated. Inspect results before approving the final sensitive FORGE task using `python -m orchestration.cli --db demo.sqlite3 approve ID` (replace ID with its actual numeric task ID), then run again.
For real local inference see INSTALL.md. OpenAI requires an environment-provided API key, model name and explicit --allow-external flag; task contents leave the computer and charges may apply. Never use sensitive data in examples.
