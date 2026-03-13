# 💰 SpendSense — AI-Powered Personal Finance Co-Pilot

SpendSense is a full-stack web app that turns raw bank statement CSV exports into actionable financial insights. Upload transactions, get automatic categorization, anomaly detection, spending forecasts, and a conversational AI advisor — all self-hosted.

![SpendSense Dashboard](docs/dashboard-preview.png)

## ✨ Features

- 📤 **CSV Upload** — drag-and-drop any bank statement CSV; auto-detects column formats
- 🏷️ **Auto-Categorization** — keyword + ML rules assign categories (Groceries, Dining, Transport, etc.)
- 📊 **Dashboard** — monthly spending bar chart, category pie chart, income vs. expense totals
- 🚨 **Anomaly Detection** — z-score statistical analysis flags unusual charges per category
- 🎯 **Budget Goals** — set monthly limits per category and track progress
- 🤖 **AI Chat Advisor** — conversational interface powered by OpenAI GPT-4o-mini (or mock mode)
- 🔐 **Auth** — JWT-based registration and login, all data isolated per user

## 🧱 Tech Stack

| Layer       | Technology                         |
|-------------|-------------------------------------|
| Frontend    | Next.js 15, React 19, Tailwind CSS  |
| Backend     | FastAPI (Python 3.12), async        |
| Database    | SQLite (dev) / PostgreSQL (prod)    |
| ORM         | SQLAlchemy 2.0 async                |
| Auth        | JWT (python-jose) + bcrypt          |
| AI          | OpenAI GPT-4o-mini (optional)       |
| Charts      | Recharts                            |
| Testing     | pytest + pytest-asyncio, Jest       |
| Deploy      | Docker + docker-compose             |
| CI/CD       | GitHub Actions                      |

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose, **or** Python 3.12 + Node.js 22

### Docker (recommended)

```bash
git clone https://github.com/YOUR_USER/spendsense.git
cd spendsense
cp .env.example .env
# Optionally add OPENAI_API_KEY to .env
docker-compose up --build
```

Open http://localhost:3000 — register an account, upload the sample CSV, explore!

### Manual / Development

**Backend:**
```bash
cd backend
pip install -r requirements.txt
cp ../.env.example .env
uvicorn backend.main:app --reload --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
NEXT_PUBLIC_API_URL=http://localhost:8000 npm run dev
```

## 🧪 Running Tests

```bash
# Backend tests
cd spendsense   # project root
pip install -r backend/requirements.txt
python -m pytest backend/tests/ -v

# Frontend lint
cd frontend && npm run lint
```

## 📁 Project Structure

```
spendsense/
├── backend/
│   ├── main.py               # FastAPI app entry point
│   ├── config.py             # Settings (pydantic-settings)
│   ├── models/               # SQLAlchemy ORM models
│   ├── routers/              # API route handlers
│   ├── services/             # Business logic (parser, categorizer, AI, anomaly)
│   ├── tests/                # pytest tests
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/app/              # Next.js app router pages
│   ├── src/components/       # Shared React components
│   ├── src/utils/api.ts      # Typed Axios API client
│   └── Dockerfile
├── sample_data/
│   └── sample_transactions.csv
├── docs/
│   ├── API.md                # API reference
│   └── USER_GUIDE.md         # End-user guide
├── .github/workflows/ci.yml  # GitHub Actions CI
├── docker-compose.yml
└── .env.example
```

## ⚙️ Configuration

Copy `.env.example` to `.env` and configure:

| Variable                | Default        | Description                          |
|-------------------------|----------------|--------------------------------------|
| `SECRET_KEY`            | (required)     | JWT signing secret — change in prod! |
| `DATABASE_URL`          | SQLite         | Swap to PostgreSQL for production    |
| `OPENAI_API_KEY`        | (optional)     | Enables real AI chat responses       |
| `OPENAI_MOCK`           | `false`        | Set `true` for rule-based responses  |
| `CORS_ORIGINS`          | localhost:3000 | Allowed frontend origins             |

## 🔒 Security Notes

- Passwords hashed with bcrypt
- JWT tokens expire after 24h (configurable)
- Input validation on all endpoints via Pydantic
- File uploads limited to 10 MB, CSV only
- No external data transmission (self-hosted)
- CORS restricted to configured origins

## Known Limitations

- No real-time bank API integration (manual CSV upload only)
- Anomaly detection requires ≥ 5 transactions per category to generate stats
- Budget tracking shows limits set, but doesn't calculate remaining spend in real-time (planned)
- OFX/QFX format not yet supported (CSV only)

## 🤝 Contributing

1. Fork the repo
2. Create a feature branch: `git checkout -b feature/my-feature`
3. Commit your changes: `git commit -m "feat: add my feature"`
4. Push and open a PR

## 📄 License

MIT License — see [LICENSE](LICENSE)

## Versioning

- `1.0.0` — Initial release (2026-03-13)
