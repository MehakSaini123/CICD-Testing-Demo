# CI/CD Testing Demo

A minimal Flask Task API used to demonstrate a three-tier automated testing
strategy wired into a GitHub Actions pipeline.

## Test layers

| Layer       | Location           | What it covers                                      |
|-------------|---------------------|------------------------------------------------------|
| Unit        | tests/unit         | Pure functions/classes in app/models.py, no Flask     |
| Integration | tests/integration  | Flask routes + real storage via Flask test client     |
| End-to-end  | tests/e2e          | Real HTTP requests against a running server            |

## Running locally

    pip install -r requirements.txt
    pytest -v --cov=app --cov-report=term-missing

## CI pipeline

.github/workflows/ci.yml runs on every push/PR to main:
1. Installs dependencies on Python 3.11 and 3.12
2. Runs unit, integration, then e2e tests as separate steps
3. Enforces an 80% minimum coverage threshold
4. Uploads JUnit XML results and an HTML coverage report as build artifacts
