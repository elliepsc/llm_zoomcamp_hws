# llm_zoomcamp_hws

Homework repo for selected LLM Zoomcamp modules.

Modules planned: 1 / 4 / 5, and possibly more later.

## Environment strategy

Use **one virtual environment at the repository root**:

```text
llm_zoomcamp_hws/
  .venv/
  pyproject.toml
  requirements.txt
  01 - rag/
  04 - evaluation/
  05 - monitoring/
```

This keeps setup simple while the modules share the same Python stack. If a future module needs incompatible package versions, create a separate environment for that module only.

## Recommended setup with uv

`uv` is the recommended modern workflow for this repo because it manages the virtual environment, dependency resolution, and lockfile from `pyproject.toml`.

From the repository root:

```powershell
# Install uv if needed
python -m pip install --upgrade uv

# Create/sync the root .venv from pyproject.toml
uv sync

# Run scripts or notebooks inside the environment
uv run python "01 - rag/hw1_agentic_rag.py"
uv run jupyter notebook
```

Useful dependency commands:

```powershell
# Add a dependency to pyproject.toml
uv add package-name

# Remove a dependency
uv remove package-name

# Refresh the lockfile/environment
uv sync
```

Commit `pyproject.toml` and `uv.lock`. Do not commit `.venv/` or `.env`.

## Classic setup with venv + requirements.txt

Use this if you do not want to use `uv`.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
pip install -r requirements.txt
```

After installing a new dependency manually:

```powershell
pip freeze > requirements.txt
```

## Environment variables

Each module can keep its own `.env` file next to its code, for example:

```text
01 - rag/.env
```

Never commit `.env` files. Keep only `.env.example` files in git.

## Modules

- `01 - rag/`: Agentic RAG homework
