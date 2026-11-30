# Install everything the snippets need

Run these from the repository root, the folder that contains `snippets/` and `.env`. Your Claude API key goes in `.env` as `CLAUDE_API_KEY=...`.

## 1 · One command for every snippet (M1–M8)

```bash
uv add "anthropic>=1,<2" python-dotenv gradio httpx \
       llama-index-core llama-index-embeddings-fastembed llama-index-llms-anthropic fastembed \
       deepeval pytest pytest-cov litellm
```

If uv says there is no `pyproject.toml`, run `uv init --bare` first, then the command above.

## Quick reference

| Command | What it does |
|---|---|
| `uv init --bare` | Creates a minimal `pyproject.toml` in the current folder |
| `uv add <package>` | Installs a package and records it in `pyproject.toml` and `uv.lock` |
| `uv sync` | Installs exactly what `pyproject.toml` and `uv.lock` list |
| `uv run python <file>.py` | Runs a file with the project's packages |
| `uv run <file>.py` | Runs a file; uses its `# /// script` block if it has one |
| `uv run --with pytest pytest <path>` | Runs tests, adding pytest just for this run |
