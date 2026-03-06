from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .database import Base, engine, SessionLocal
from .routers import auth, clients, compliance, dashboard, export, reminders
from .seed import seed_data

app = FastAPI(title="CA Compliance Tracker", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)
with SessionLocal() as db:
    seed_data(db)

app.include_router(auth.router)
app.include_router(clients.router)
app.include_router(compliance.router)
app.include_router(dashboard.router)
app.include_router(reminders.router)
app.include_router(export.router)

frontend_dir = Path(__file__).resolve().parents[1] / "frontend"
app.mount("/static", StaticFiles(directory=frontend_dir), name="static")


@app.get("/")
def root():
    return FileResponse(frontend_dir / "index.html")


@app.get("/dashboard")
def dashboard_page():
    return FileResponse(frontend_dir / "dashboard.html")
