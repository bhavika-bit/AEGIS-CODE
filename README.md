# AEGIS-CODE

A flat-folder MVP of a memory-augmented coding agent. Anthropic generates Python code, Gemini independently reviews it, SQLite stores task memories, and a private Docker manager executes code in short-lived isolated containers.

## File layout

All project files are directly inside this folder. There are no source subfolders.

## Requirements

- Docker Engine and Docker Compose plugin
- Anthropic API key and Gemini API key
- Internet access for API provider calls

**API billing note:** Claude chat access does not automatically include free Anthropic API calls. Anthropic API usage may require billing/credits. Gemini free-tier availability and limits depend on account, region and current Google AI Studio terms.

## Configure and run

1. Copy `.env.example` to `.env`.
2. Add your API keys to `.env`.
3. From this folder, run:

```bash
docker compose up --build -d
```

4. Open `http://localhost:8000`. API docs: `http://localhost:8000/docs`.
5. Stop with `docker compose down`.

Do not commit `.env` to GitHub.

## First test

- Repository: `demo-repo`
- Task: `Write a Python function called add(a, b) that returns the sum and include a short example.`
- Keep execution enabled and click **Generate · Execute · Review**.

## API endpoints

- `GET /health`
- `GET /api/config`
- `POST /api/run`
- `GET /api/memories?repo=demo-repo`
- `POST /api/memories`
- `GET /api/tasks`

## GitHub

Create a repository and upload/push the contents of this folder. GitHub hosting stores the code; it does not run Docker Compose. To run the app, clone the repository onto a machine with Docker installed, create `.env`, then run the command above.

## Important scope and security limits

This is a single-user development MVP, not a production multi-tenant service. Memory retrieval is lexical SQLite matching, not vector/pgvector retrieval. Feedback is logged but no reward model or DPO training is implemented. It generates one Python code response rather than applying multi-file Git patches.

The sandbox manager mounts the Docker socket, which is a powerful host-level capability. It is not publicly exposed in this Compose configuration, but a compromised manager could control Docker on the host. Use only on a dedicated development machine. Do not expose port 8090 or deploy this exact setup for hostile public users. Production needs a hardened isolated worker/VM, authentication, authorization, quotas and auditing.
