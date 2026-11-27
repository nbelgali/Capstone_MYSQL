# Capstone_MySQL

# NetPulse

A small FastAPI network-monitoring architecture exercise. It does not ping real devices. In-memory storage is the default; optional MySQL storage persists data across application restarts.

## Setup and run

From the project root on Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
uvicorn app.main:app --reload
```

In VS Code, select **Python: Select Interpreter** and choose `.venv/bin/python`. Open http://127.0.0.1:8000/docs for Swagger UI or http://127.0.0.1:8000/openapi.json for the generated contract. FastAPI builds OpenAPI from the routes, response codes, type annotations, and Pydantic models.

Run the tests from the project root:

```bash
python -m pytest -q
```

## Swagger walkthrough

Restart the server for a clean state, then open `/docs`:

1. Use **POST /devices**, select **Try it out**, and execute:

   ```json
   {"device_id":"RTR-101","name":"Branch Router","device_type":"router","ip_address":"192.168.10.1","status":"online"}
   ```

   Expect HTTP 201. Registering the same ID again returns 409.
2. Use **PATCH /devices/{device_id}/status** with `RTR-101` and `{"status":"offline"}`. Expect HTTP 200 and offline status. Execute the same PATCH again.
3. Use **GET /alerts**. Expect exactly one alert for `RTR-101`. Starting offline creates no alert; returning online and going offline again creates another.
4. **GET /health** returns `{"status":"ok"}`. Unknown device IDs return 404; invalid fields return 422.

## Architecture

- Routes validate requests, return responses, and translate service errors into HTTP status codes.
- The service enforces duplicate and missing-device rules and detects online-to-offline transitions.
- The repository owns the instance-level device dictionary and alert list, returning copies to protect stored data.
- The event hook creates a UTC-timestamped alert and saves it via the repository.

The layers run together as one deployable modular monolith. A future database-backed repository implementing the same methods could replace the in-memory repository without changing the service's business rules; it would also need appropriate persistence and concurrency handling.

## Push to GitHub

Create or use a repository you have permission to push to. From the project root:

```bash
git init
git add .
git commit -m "Build NetPulse monitoring API"
git branch -M main
git remote set-url origin https://github.com/nbelgali/Capstone.git
git push -u origin main
```

GitHub may ask you to authenticate. If the remote already has commits, do not force-push: inspect its contents and integrate its history first, or use a new repository. If `origin` already exists, inspect it with `git remote -v` before changing it.

## Optional MySQL persistence

Install and start MySQL, create a database and user, then copy `.env.example` to `.env` and set your own credentials. `.env` is ignored by Git; do not commit database passwords. With no database URL configured, the API continues to use in-memory storage.

Apply the included migrations from the project root:

```bash
alembic upgrade head
alembic current
```

The initial migration creates `devices` and `alerts`; the next adds nullable `devices.location`. To preview SQL without connecting to MySQL, set `DATABASE_URL` and run `alembic upgrade head --sql`. For future model changes, generate and apply a migration with `alembic revision --autogenerate -m "describe schema change"` and `alembic upgrade head`; use `alembic downgrade -1` to reverse the latest migration.

The API selects MySQL when `.env` supplies a `DATABASE_URL` (or `MYSQL_HOST`); otherwise it retains the in-memory repository. Tests use memory by default. To run the optional MySQL integration test, create a dedicated database ending in `_test`, set `NETPULSE_TEST_DATABASE_URL` to it, and run `python -m pytest -q`. The integration fixture drops its tables, so never point it at a non-test database.
