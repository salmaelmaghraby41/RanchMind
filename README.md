# RanchMind 🐄

Smart management system for cattle & buffalo farms (graduation project).

RanchMind digitizes daily farm operations: animal profiles, medical records, vaccinations,
gestation/calving tracking (283 days for cows, 315 for buffaloes), daily milk yield,
feed/medicine inventory, audit logs, and role-based access (Manager, Veterinarian, Worker).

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

## Run the frontend

Open `ranchmind-front/index.html` in the browser (backend must be running on port 8000).
