# Election Poll — Real-time voting demo

Full-stack demo for **audience voting** (one vote per browser session) and an **admin dashboard** with **live vote totals** over **Socket.io**.

| Layer | Stack |
|-------|--------|
| **Frontend** | React (Vite) |
| **Backend** | Python (Flask + Flask-SocketIO + SQLite) |

## Features

- **Audience (`/`)**: pick one of up to **five** default nominees; **one vote per session**.
- **Admin (`/admin`)**: default seeded user; **total votes**, **per-nominee counts**, **bar chart**, **pie chart**, updated in **real time**.
- **Seeder**: `server/seed.py` creates nominees + admin user.

## Prerequisites

- **Python 3.10+**
- **Node.js 18+** and npm (for the React client only)
- Optional: **Docker** + **Docker Compose**

---

## Local setup

### 1. Backend (Python)

```bash
cd server
python -m venv .venv
```

**Windows (Command Prompt):**

```cmd
.venv\Scripts\activate
pip install -r requirements.txt
python seed.py
python run.py
```

**Windows (PowerShell):**

```powershell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python seed.py
python run.py
```

API listens on **http://localhost:3001**.

Default admin (after seed):

| Field    | Value      |
|----------|------------|
| Username | `admin`    |
| Password | `admin123` |

### 2. Frontend (React)

In a **second** terminal:

```bash
cd client
npm install
npm run dev
```

Open **http://localhost:5173**. Vite proxies `/api` and `/socket.io` to port **3001**.

### 3. Try it

1. Vote on the home page.
2. Sign in at **Admin** (`admin` / `admin123`).
3. Cast another vote from **Incognito** and watch the admin dashboard update live.

---

## Stop / fresh start

**Stop:** `Ctrl+C` in each terminal.

**Reset database (Command Prompt):**

```cmd
cd server
del /f /q data\poll.db
python seed.py
python run.py
```

---

## Docker

From the `election-poll` folder:

```bash
docker compose up --build
```

Open **http://localhost:8080**. Same admin credentials unless you set `ADMIN_USERNAME` / `ADMIN_PASSWORD` before the first seed.

```bash
docker compose down
```

---

## Backend layout (Python)

```
server/
├── app/
│   ├── __init__.py      # Flask app factory
│   ├── config.py
│   ├── db.py            # SQLite
│   ├── auth.py          # JWT + bcrypt
│   ├── routes.py        # REST /api/*
│   ├── socket_events.py # Socket.io live stats
│   ├── stats_service.py
│   └── seed.py
├── requirements.txt
├── run.py               # python run.py
└── seed.py              # python seed.py
```

## Environment variables (backend)

| Variable           | Purpose                |
|--------------------|------------------------|
| `PORT`             | HTTP port (default `3001`) |
| `SQLITE_PATH`      | SQLite file path       |
| `SESSION_SECRET`   | Flask session signing  |
| `JWT_SECRET`       | Admin JWT + sockets    |
| `ADMIN_USERNAME`   | Seeded admin username  |
| `ADMIN_PASSWORD`   | Seeded admin password  |

---

## Troubleshooting

| Problem | Fix |
|---------|-----|
| `python` not found | Install Python 3.10+ and reopen the terminal |
| `pip install` fails | Use a venv: `python -m venv .venv` then activate and retry |
| Vote page empty / failed to load | Start **backend first**; check http://localhost:3001/api/health |
| Admin login fails | Run `python seed.py` in `server` |
| Port 3001 in use | Close the old terminal running `python run.py` |
| Second vote blocked | Expected in same browser; use Incognito for another voter |

---

## Security note

Defaults are for **local/demo** only. Change secrets and passwords before any real deployment.
