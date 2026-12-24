# Contributing to UrbanTwinAI

Welcome! UrbanTwinAI is a research prototype for city simulation and geospatial analytics. We welcome reproducible bug fixes, tests, accessibility improvements, documentation and thoughtful feature proposals from contributors of all experience levels.

## Find a task

- [Good first issues](https://github.com/samyak1hub/UrbanTwinAI/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22): small, well-scoped tasks.
- [Help wanted](https://github.com/samyak1hub/UrbanTwinAI/issues?q=is%3Aissue+is%3Aopen+label%3A%22help+wanted%22): work that benefits from community help.
- Read the issue, linked files and acceptance criteria. Check for existing work and comment with a brief proposed approach before starting. Please wait for coordination if another contributor has already volunteered.
- If no issue matches your idea, open a feature proposal. Security-sensitive findings should be raised privately with the maintainer, not disclosed in a public issue.

## Local development

The CI and Docker builds use Python 3.12 and Node.js 24. Install Git, Python and Node/npm; Docker is optional. Fork the repository, then clone your fork:

```sh
git clone https://github.com/YOUR_USERNAME/UrbanTwinAI.git
cd UrbanTwinAI
git remote add upstream https://github.com/samyak1hub/UrbanTwinAI.git
git switch -c fix/short-description
python -m venv .venv
```

Activate the environment (`source .venv/bin/activate` on Linux/macOS; `.venv\Scripts\Activate.ps1` on Windows PowerShell), then run from the repository root:

```sh
python -m pip install -r requirements-dev.txt
python -m uvicorn backend.app.main:app --reload --port 8000
```

In a separate terminal, from the root:

```sh
cd frontend
npm ci
npm run dev
```

Open http://localhost:5173. API docs: http://localhost:8000/docs. Check the backend at http://localhost:8000/api/v1/health. The Vite dev server proxies API calls to the backend.

For geospatial work, see [Adding a City](docs/ADDING_A_CITY.md) and use the bundled synthetic Testville data pack when appropriate. No production credentials or external sensor measurements are required for offline mock/fixture tests. Some features fetch external data; report a failed provider separately from a code defect. The [Docker quick start](README.md#quick-start) is another option.

## Repository map

| Location | Purpose |
|---|---|
| `frontend/src/components/` | React workspaces, maps and UI |
| `frontend/src/services/` | Frontend data loading and analytics |
| `backend/app/routers/` | FastAPI endpoints |
| `ai_engine/` | Traffic, energy, flood, environment and agentic models |
| `config/` | City settings and feature switches |
| `frontend/public/data/` | Bundled geospatial and simulation artifacts |
| `tests/` and `frontend/tests/` | Python, unit and browser tests |
| `docs/` | Model cards, data limitations and architecture |

## Check your changes

Run the relevant checks before opening a PR. From the root with the environment activated:

```sh
python -m pytest -v
# For a top-level module-specific suite, pass its path explicitly:
python -m pytest tests/test_energy_api.py -v
```

For frontend changes:

```sh
cd frontend
npm run lint
npm run test:unit
npm run build
```

For browser changes, follow [the testing guide](docs/TESTING.md#automated-browser-testing) and run the relevant browser script against a local instance. Use mock APIs and small synthetic fixtures wherever possible. Test normal, error and empty-data states. If you cannot run a check, explain why in your PR.

## Open a pull request

1. Keep the change focused; don't bundle unrelated refactors or generated datasets.
2. Use meaningful commits and describe the behavior before and after your change.
3. Link the issue (for example, `Closes #123` when fully addressed). Include reproduction steps, test output and screenshots for UI changes.
4. Open the PR against `main` from your fork, respond to feedback and wait for review. CI must pass or failures must be explained before a merge decision.
5. Be honest about AI assistance when relevant; understand and verify all code you submit. No bulk automated PRs, meaningless edits, fake participation or reciprocal contribution arrangements.

## Research integrity and community

- Preserve simulation-only, hypothetical, source, freshness, uncertainty and spatial-coverage limitations. Never present research results as operational traffic, flood, emergency or energy guidance.
- Do not commit credentials, personal incident records, large regenerated artifacts, or third-party data without checking licensing and provenance.
- Be respectful and constructive; discuss changes on their merits. Harassment, discrimination, spam and abusive behavior are not welcome.
- Contributions to the project are under its [MIT license](LICENSE). Verify that third-party data or code can be redistributed under its own terms.

Thank you for contributing.
