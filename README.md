# Your Therapist

Django app that connects people with registered therapists.

## Run locally

```bash
docker compose up -d db                      # Postgres 17 in Docker, on localhost:5433
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env                         # then set a SECRET_KEY
python manage.py migrate
python manage.py runserver                   # http://127.0.0.1:8000
```

Reset the database: `docker compose down -v`
