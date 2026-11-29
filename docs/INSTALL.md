# Installation
Extract into a private directory. Install Python 3.11–3.13 from python.org. Core runtime uses the standard library.
Windows: run START-HERMES.cmd. Linux: run `sh start-hermes.sh`.
Both commands report health. Run `python control.py dashboard` to start the loopback dashboard; use the password printed in the terminal. Do not expose it to the internet.
Optional local inference: install Ollama separately from its official distribution, review model terms, and pull qwen2.5:3b if suitable for your hardware. Run `python launch.py queue`, enter a non-sensitive objective and confirm, then `python launch.py run`. Each run executes one eligible task. Inspect `python launch.py status`.
No Windows or live inference acceptance test has been completed. No third-party integrations are installed automatically.
