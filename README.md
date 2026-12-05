# RanchMind 🐄

Smart management system for cattle & buffalo farms (graduation project).

RanchMind digitizes daily farm operations: animal profiles, medical records, vaccinations,
gestation/calving tracking (283 days for cows, 315 for buffaloes), daily milk yield,
feed/medicine inventory, audit logs, and role-based access (Manager, Veterinarian, Worker).

**Team guide (Arabic):** [`docs/team-guide.html`](docs/team-guide.html) explains every service,
fix and deployment step in detail. Download it and open it in a browser.

## Structure

| Folder | Stack |
|---|---|
| `ranchmind_backend/` | Python, FastAPI, SQLAlchemy, Pydantic, MySQL |
| `ranchmind-front/` | HTML, Tailwind CSS, JavaScript (RTL Arabic dashboard) |

## Run the backend locally

```powershell
cd ranchmind_backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env   # then edit DATABASE_URL
uvicorn app.main:app --reload
```

API docs: http://127.0.0.1:8000/docs

Smart features (rules live in `app/farm_rules.py`):

- `POST /gestations/` computes `Expected_Calving_Date` on the server: mating date + 283 days (cow) or + 315 days (buffalo).
- `GET /gestations/calving-date?animal_id=..&mating_date=..` previews that date without saving.
- `GET /alerts/` returns current alerts, most urgent first: milk drop ≥ 20%, calving soon/overdue,
  vaccinations overdue/due, stock expired/expiring/low.

## Run the frontend

Open `ranchmind-front/index.html` in the browser (backend must be running on port 8000).

## Deploy (Vercel)

One Vercel project serves both parts:

- `ranchmind-front/` → the site root (`/`)
- `api/index.py` → the FastAPI backend under `/api` (e.g. `/api/health`, `/api/docs`)

Every push to `main` deploys to production automatically; other branches get preview URLs.

Setup:
1. Import this GitHub repo in Vercel (Framework preset: **Other**, root directory: repo root).
2. Add the environment variable `DATABASE_URL` pointing to a **cloud** MySQL database
   (`localhost` is not reachable from Vercel). The Aiven *Service URI* can be pasted as-is;
   the backend switches it to PyMySQL and connects over SSL.
3. In Google Cloud Console → OAuth client → *Authorized JavaScript origins*, add the Vercel domain.

### Moving local data to Aiven

Add `CLOUD_DATABASE_URL=<Aiven Service URI>` to `ranchmind_backend/.env`, then:

```powershell
cd ranchmind_backend
venv\Scripts\python.exe scripts\copy_to_cloud.py
```

It creates the tables in Aiven and copies every row (same IDs). It stops if the cloud tables already have data.

> The project currently uses **TiDB Cloud Starter** (free, MySQL-compatible) instead of Aiven,
> because Aiven no longer offers a free MySQL plan. The same scripts work with any MySQL URL.

### Test data

```powershell
venv\Scripts\python.exe scripts\seed_test_data.py --cloud   # or without --cloud for local
```

Adds cows/buffaloes, 14 days of milk records and ready-made cases for the smart alerts
(milk drop > 20%, calving within a week, overdue vaccination, low/expiring stock).
