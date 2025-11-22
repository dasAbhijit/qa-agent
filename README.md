# qa-agent

A small orchestration scaffold that splits a QA workflow into dedicated LLM-based agents.

**Project**: `qa-agent`

**Description**: A lightweight manager agent (`root_agent`) coordinates seven specialized child agents responsible for importing documents, reviewing, defining scope, objectives, deliverables, environment/data needs, and producing testing estimates.

**Features**

- Clear separation of responsibilities across agents.
- Simple, extensible agent definitions using the `google.adk.agents.llm_agent.Agent` class.
- Ready for hooking into orchestration logic that passes structured outputs between agents.

**Quick Start**

- Ensure you have Python installed and the repo checked out.
- From the repository root run the import check:

```bat
python -c "import qa_agent.agent"
```

If that runs without error, the agent definitions import successfully.

**Prerequisites**

- Python 3.10+ (3.11 recommended)
- Git

**Environment setup (Windows - `cmd.exe`)**

1. Create and activate a virtual environment:

```bat
python -m venv .venv
.venv\Scripts\activate
```

2. Upgrade pip and install dependencies:

```bat
python -m pip install --upgrade pip
pip install -r requirements.txt
```

The repository includes a pinned `requirements.txt` for reproducible installs. Current contents:

```
google-adk==0.1.0
pytest==7.4.0
python-dotenv==1.0.0
requests==2.31.0
```

**Run / Verify**

- Quick import check (from repo root):

```bat
python -c "import qa_agent.agent"
```

- If you want an orchestrator, create `qa_agent/runner.py` that invokes the child agents in order; I can scaffold this for you.

**Development**

- Recommended workflow:
  - Create a branch: `git checkout -b feat/orchestrator`
  - Add small, focused commits.
  - Add unit tests for orchestrator behavior using `pytest`.

**Testing**

- Install `pytest` into your virtualenv and add tests under `tests/`.
- Run tests:

```bat
pytest -q
```

**Troubleshooting**

- If imports fail, verify `PYTHONPATH` or run from the repository root.
- If dependency installation fails, check Python version and network access.

**Next steps I can help with**

- Add a minimal orchestrator (`qa_agent/runner.py`) that demonstrates passing outputs between agents.
- Create `requirements.txt` with pinned dependency versions.
- Add basic unit tests and a CI workflow.

**Project Structure**

- `qa_agent/agent.py`: Defines `root_agent` (manager) and child agents (`import_agent`, `review_agent`, `scope_agent`, `objectives_agent`, `deliverables_agent`, `env_data_agent`, `estimate_agent`).
- `qa_agent/__init__.py`: Package init.

**Usage**

- The current module defines agents only. To execute an orchestration flow, add a small runner that invokes each child agent in order and passes outputs to the next. If you want, I can add a minimal orchestrator in `qa_agent/runner.py`.

**Contributing**

- Open an issue or submit a pull request. Keep changes small and well documented.

**License**

- Add your preferred license file (e.g., `LICENSE`) to this repository.

**Contact**

- For questions or next steps, request: add orchestration, add tests, or wire to a real LLM client.
