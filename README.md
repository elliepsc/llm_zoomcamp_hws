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

Recommended workflow:

```powershell
python -m pip install --upgrade uv
uv sync

uv run python "01 - rag/hw1_agentic_rag.py"
uv run jupyter notebook
```

Dependency updates:

```powershell
uv add package-name
uv remove package-name
uv sync
```

Commit `pyproject.toml` and `uv.lock`; ignore `.venv/` and `.env`.

## Classic setup with venv + requirements.txt

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

```powershell
pip freeze > requirements.txt
```

## Modules

- `01 - rag/`: Agentic RAG homework
