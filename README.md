# Validation API

A FastAPI service that validates North American names, email addresses, and
phone numbers — served via Gunicorn + Uvicorn workers and fronted by Nginx.

---

## Project Structure

```
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI app & /validate endpoint
│   └── validators.py        # Validation logic
├── config/
│   ├── gunicorn.conf.py     # Gunicorn configuration
│   └── nginx.conf           # Nginx reverse-proxy config
├── scripts/
│   ├── client.py            # Async stress-test client
│   ├── generate_mock_data.py
│   ├── mock_data.csv        # 1 200 pre-generated test records
│   └── smoke_test.py        # Quick smoke test (requires live server)
├── tests/
│   ├── test_validators.py   # Unit tests
│   └── test_api.py          # Integration tests
├── requirements.txt
└── README.md
```

---

## 1. Setup

### 1.1 Create and activate a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 1.2 Install dependencies

```bash
pip install -r requirements.txt
```

---

## 2. Running the API

### Development (auto-reload)

```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### Production (Gunicorn + Uvicorn workers)

```bash
gunicorn app.main:app -c config/gunicorn.conf.py
```

---

## 3. Nginx Reverse Proxy
After adding the nginx reverse proxy we can acess app on http://localhost (using nginx)
We can also acess the app directly using gunicorn server http://localhost:8080 (just gunicorn)

### Linux

```bash
sudo cp config/nginx.conf /etc/nginx/sites-available/validation_api
sudo ln -s /etc/nginx/sites-available/validation_api /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### macOS (Homebrew)
Change the nginx logging path for mac in config/nginx.conf

```bash
sudo cp config/nginx.conf /opt/homebrew/etc/nginx/servers/validation_api.conf
nginx -t
brew services restart nginx
```

> **Note for macOS:** change `listen 80` to `listen 8080` in `nginx.conf`
> since port 80 requires root on Mac.

---

## 4. API Reference

### `POST /validate`

**Request body (JSON):**

| Field       | Type   | Description                                   |
|-------------|--------|-----------------------------------------------|
| `full_name` | string | First + last name (French accents supported)  |
| `email`     | string | Standard email address                        |
| `phone`     | string | North American phone number                   |

**Example:**

```bash
curl -X POST http://localhost/validate \
  -H "Content-Type: application/json" \
  -d '{"full_name": "François Tremblay", "email": "f.tremblay@example.com", "phone": "+1 (514) 555-1234"}'
```

**Success (HTTP 200):**

```json
{ "success": true, "errors": {} }
```

**Validation error (HTTP 422):**

```json
{
  "success": false,
  "errors": {
    "phone": "Phone must be a valid North American number."
  }
}
```

### Validation rules

| Field       | Rules |
|-------------|-------|
| `full_name` | Letters (including accented), hyphens, apostrophes. At least two words. |
| `email`     | Standard format. No consecutive dots. Domain labels can't start/end with `-`. |
| `phone`     | NANP format. Area code and exchange must start with 2–9. Balanced parentheses. |

---

## 5. Generating Mock Data

```bash
python scripts/generate_mock_data.py
```

Generates `scripts/mock_data.csv` with 1 200 records (~80% valid, ~20% invalid).

---

## 6. Stress Test Client

Server must be running first, then in a second terminal:

```bash
python scripts/client.py
```

Options:

| Flag            | Default                           | Description                     |
|-----------------|-----------------------------------|---------------------------------|
| `--url`         | `http://localhost/validate`       |  Endpoint URL                   |
| `--csv`         | `scripts/mock_data.csv`           | Path to CSV file                 |
| `--concurrency` | `50`                              | Max simultaneous requests       |

---

## 7. Tests

### Unit + Integration tests (no server needed)

```bash
pytest tests/ -v
```

---

## 8. Linting

```bash
ruff check .
```
