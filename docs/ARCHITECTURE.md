# Architecture
Founder approval -> OMEGA -> LEGION -> selected specialist -> AEGIS -> PROMETHEUS -> FORGE.
The default workflow is a six-task sequential plan, not a fourteen-agent parallel swarm.
SQLite stores workflow state, project records, memory and review ledgers. The provider interface supports mock, Ollama and OpenAI. The scheduler issues local reminders and health checks, not autonomous model execution. The dashboard exposes aggregate status on loopback with Basic authentication.
Review outputs are advisory; approval flags are not authentication or a sandbox. Backups are plaintext and not cross-database atomic. See PUBLIC-RELEASE-REVIEW.md.
