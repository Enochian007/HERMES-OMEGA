# Portable runtime
Python 3.10+ standard library. Run from repository root.
```
python -m orchestration.cli --db demo.db plan "Design a project" --specialist ROOT
python -m orchestration.cli --db demo.db run --provider mock
python -m orchestration.cli --db demo.db status
```
Approve the pending FORGE task by its ID, then run again. Use a fresh database for real AI work; mock outputs are persisted and must not be treated as real evidence.
For local Ollama, install and start Ollama separately, pull a suitable model, then use `run --provider ollama --model YOUR_MODEL`. For OpenAI, set OPENAI_API_KEY in the local environment and use `run --provider openai --model YOUR_MODEL --allow-external`. This explicitly permits task data transmission and potential charges. No secrets in prompts or database. No shell tools or deployment. Six calls maximum per CLI run, 512 requested output tokens per call, 64 KiB response cap, 20-second socket timeout (not a total deadline). No global spending cap. Provider responses are untrusted; review all outputs. Local approval is bookkeeping, not authentication. Interrupted tasks need manual investigation. Live providers not tested; model compatibility varies. SQLite stores plaintext task content. No continuous scheduler.
