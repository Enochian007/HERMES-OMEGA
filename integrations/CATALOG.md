# External integration catalog

All candidates disabled. No third-party source bundled. Dependency descriptions are planning estimates, not verified minimum requirements. Confirm exact commit, license, model terms and dependencies before installation.

| Name | Category | Dependency planning | License hint | Evidence |
|---|---|---|---|---|
| [CrewAI](https://github.com/crewAIInc/crewAI) | framework | Python; model provider | MIT | secondary |
| [LangGraph](https://github.com/langchain-ai/langgraph) | framework | Python or JavaScript; model provider | MIT | secondary |
| [AutoGen](https://github.com/microsoft/autogen) | framework | Python; model provider | MIT code; documentation terms differ | secondary |
| [smolagents](https://github.com/huggingface/smolagents) | framework | Python; isolated execution environment | Apache-2.0 | secondary |
| [Wan](https://github.com/Wan-Video/Wan2.1) | model | PyTorch; GPU strongly recommended | Apache-2.0 | upstream |
| [OpenHands](https://github.com/OpenHands/OpenHands) | agent | Python; isolated runtime; model provider | MIT core; verify extensions | secondary |
| [Aider](https://github.com/Aider-AI/aider) | agent | Python; Git; model provider | Apache-2.0 | unverified |
| [MetaGPT](https://github.com/FoundationAgents/MetaGPT) | framework | Python; model provider | MIT | unverified |
| [FFmpeg](https://github.com/FFmpeg/FFmpeg) | utility | Native binaries; codec-dependent | LGPL/GPL depending on build | unverified |
| [GPT Researcher](https://github.com/assafelovic/gpt-researcher) | agent | Python; search and model providers | Apache-2.0 | unverified |
| [ComfyUI](https://github.com/Comfy-Org/ComfyUI) | utility | Python; PyTorch; model weights | GPL-3.0 | unverified |
| [Remotion](https://github.com/remotion-dev/remotion) | utility | Node.js; browser; rendering resources | Custom terms; review commercial use | unverified |
| [Whisper](https://github.com/openai/whisper) | model | Python; PyTorch; FFmpeg | MIT | unverified |
| [Piper](https://github.com/OHF-Voice/piper1-gpl) | model | Voice weights; native runtime | GPL-3.0 for current OHF project; voice terms separate | unverified |
| [Browser Use](https://github.com/browser-use/browser-use) | agent | Python; browser; model provider | MIT | upstream |
| [Postiz](https://github.com/gitroomhq/postiz-app) | utility | Node.js; database; service credentials | AGPL-3.0 | unverified |
| [Activepieces](https://github.com/activepieces/activepieces) | utility | Containers or Node.js; service dependencies | MIT core; enterprise terms separate | secondary |
| [Stripe Python](https://github.com/stripe/stripe-python) | utility | Python; network; API credentials | MIT | unverified |
| [Matomo](https://github.com/matomo-org/matomo) | utility | PHP; database; web server | GPL-3.0 | unverified |
| [Ollama](https://github.com/ollama/ollama) | utility | Native runtime; model-dependent RAM | MIT; model terms separate | unverified |
| [Mem0](https://github.com/mem0ai/mem0) | utility | Python; model and storage providers | Apache-2.0 | unverified |
| [Promptfoo](https://github.com/promptfoo/promptfoo) | utility | Node.js; optional model provider | MIT | unverified |
| [Langfuse](https://github.com/langfuse/langfuse) | utility | Server stack; database; storage | MIT core; enterprise terms separate | unverified |
| [Playwright](https://github.com/microsoft/playwright) | utility | Browser binaries; language runtime | Apache-2.0 | unverified |

For 16 GB RAM, test one small local model first. Do not co-host multiple heavy model or container workloads. Video generation is deferred pending GPU and memory checks.
