import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware
from database import init_db
import auth, dashboard, styles, samples, qa, dispatch, brands, merchants, users, wash
import indent, wip, output, alerts, analytics

# Use environment variable for secret key (important for Render deployment)
SECRET_KEY = os.environ.get("SECRET_KEY", "nexasync-plm-secret-2025-aquarelle")

app = FastAPI(title="NexaSync Apparel PLM", description="Sample Lifecycle Tracking System")
app.add_middleware(SessionMiddleware, secret_key=SECRET_KEY)
app.mount("/static", StaticFiles(directory=os.path.join(os.path.dirname(__file__), "static")), name="static")

@app.on_event("startup")
def startup():
    init_db()

for r in [auth, dashboard, styles, samples, qa, dispatch, brands, merchants, users, wash,
          indent, wip, output, alerts, analytics]:
    app.include_router(r.router)

@app.get("/")
def root():
    return RedirectResponse("/login", 302)

@app.get("/health")
def health():
    return {"status": "ok", "app": "NexaSync PLM"}
