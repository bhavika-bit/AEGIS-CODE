# AEGIS-CODE

A runnable MVP of a memory-augmented coding agent. Anthropic generates candidate code; Gemini independently reviews it; an isolated Docker execution manager runs generated Python; SQLite persists task memories and AI-review feedback records.

> **Scope honesty:** This is a deployable MVP, not the complete research system described in the architecture. Memory retrieval is a lightweight lexical baseline (not pgvector/learned retrieval). The current feedback table logs reviewer outcomes but does not train a reward model or run DPO. The sandbox is an ephemeral, network-disabled Docker container, but the sandbox manager requires access to the Docker socket. Treat this as a single-user development prototype, not a hostile multi-tenant production service. For public deployment, replace the manager with a hardened remote gVisor/Firecracker worker and add authentication, authorization, rate limits, secret management and audit retention controls.

## 1. Requirements

- Docker Engine + Docker Compose plugin
- Anthropic API key
- Gemini API key
- Internet access from the API container for provider calls

**Provider access:** Anthropic's consumer chat access does not automatically include free API calls. API usage may require billing/credits. Gemini API free-tier availability and limits depend on the account, region and current Google AI Studio terms. Check provider dashboards before running tasks.

## 2. Configure

```bash
cp .env.example .env
```

Edit `.env` and set:

```env
ANTHROPIC_API_KEY=your_anthropic_api_key
GEMINI_API_KEY=your_gemini_api_key
ANTHROPIC_MODEL=claude-haiku-4-5-20251001
GEMINI_MODEL=gemini-2.5-flash
```

Model IDs are configurable. If a model is unavailable to your account or has been retired, select a currently supported model in the provider console and update `.env`.

## 3. Run locally

```bash
docker compose up --build
```

Open http://localhost:8000 . API docs: http://localhost:8000/docs . Health: http://localhost:8000/health .

To stop:

```bash
docker compose down
```

To also remove stored task and memory data:

```bash
docker compose down -v
```

## 4. First test

- Set repository identifier to `demo-repo`.
- Task: `Write a Python function called add(a, b) that returns the sum and include a short example.`
- Leave execution enabled.
- Click **Generate · Execute · Review**.
- Inspect generated code, sandbox output and Gemini's review.
- Add a manual memory and refresh the memory panel.

The runner executes the returned text as Python. If the model returns Markdown or a unified diff rather than executable Python, execution may fail; the review will receive that evidence. This MVP does not yet apply multi-file diffs to a checked-out Git repository.

## 5. API

- `GET /health`
- `GET /api/config`
- `POST /api/run` with `{ "repo": "demo-repo", "task": "...", "repo_context": "...", "execute": true }`
- `GET /api/memories?repo=demo-repo`
- `POST /api/memories` with `{ "repo": "demo-repo", "kind": "procedural", "content": "..." }`
- `GET /api/tasks`

## 6. GitHub deployment

1. Create a new empty GitHub repository.
2. Extract this ZIP and push its contents:

```bash
git init
git add .
git commit -m "Initial AEGIS-CODE MVP"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/aegis-code.git
git push -u origin main
```

3. On a machine with Docker Engine, clone the repository, create `.env` from `.env.example`, add keys and run `docker compose up --build -d`.
4. Do not commit `.env`. The included GitHub Actions workflow runs lightweight tests; it does not deploy the Docker-socket sandbox to a public host.

GitHub repository hosting alone does not run Docker Compose. For a public hosted deployment, use a VM or container platform and move sandbox execution to a separate hardened worker. Never expose port 8090 or mount the Docker socket into a public-facing application.

## 7. Security notes

The API container can reach provider APIs. The sandbox manager is on a private Docker network and launches each candidate in a fresh container with `network_mode=none`, read-only root filesystem, no capabilities, non-root UID, no-new-privileges, memory/CPU/PID limits and forced cleanup. The candidate container receives no API keys or host mounts.

The manager itself mounts `/var/run/docker.sock`; anyone who can compromise or control that manager may gain host-level Docker control. Keep it private, use a dedicated development machine, and do not deploy this exact compose file as a public multi-user service. A production deployment needs a separate VM/host or a hardened sandbox service with a narrow authenticated protocol.

Also note: Gemini receives the generated code and task for review. Do not submit proprietary or sensitive source unless permitted by your organization's data policy.

## 8. Current limitations / next research increments

- Replace lexical memory matching with PostgreSQL + pgvector and embedding-based retrieval.
- Add repository checkout, structured multi-file patch application and Git diff approval.
- Add episodic/semantic/procedural memory extraction with evidence and staleness tracking.
- Store chosen/rejected candidate pairs from multiple candidates; current implementation logs one candidate and reviewer rationale only.
- Add reward-model training, DPO and held-out evaluation before claiming RLAIF policy improvement.
- Add authentication, user isolation, request quotas and secure remote sandboxing before public deployment.
