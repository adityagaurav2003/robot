ORo Telemetry Dashboard – Quick Start Guide
Scope: setup, database migration, and run instructions only

Prerequisites
Python 3.11 + with venv

Docker 20 + (to run PostgreSQL)

git, pip

1 · Clone & create a virtual-env
bash
git clone https://github.com/<your-org>/oro-telemetry.git
cd oro-telemetry

python -m venv venv
# Windows
.\venv\Scripts\activate
# macOS / Linux
source venv/bin/activate
2 · Install backend dependencies
bash
pip install --upgrade pip
pip install -r requirements.txt
3 · Start PostgreSQL in Docker
bash
docker run -d --name oro-postgres \
  -e POSTGRES_USER=oro \
  -e POSTGRES_PASSWORD=oro \
  -e POSTGRES_DB=telemetry \
  -p 5432:5432 postgres:15
The API expects this connection string
postgresql+asyncpg://oro:oro@localhost:5432/telemetry
(already referenced in .env).

4 · Apply Alembic migrations
bash
alembic upgrade head
This creates the required tables:

text
robot_device
telemetry_metric
telemetry_data
alembic_version
5 · Run the FastAPI server
bash
uvicorn backend.app.main:app --reload --env-file .env
Console should end with:

text
Application startup complete.
Uvicorn running on http://127.0.0.1:8000
6 · Verify
Resource	URL
Swagger / OpenAPI	http://127.0.0.1:8000/docs
Live dashboard	http://127.0.0.1:8000/static/tasks.html
Health probe	http://127.0.0.1:8000/health (returns 204)
