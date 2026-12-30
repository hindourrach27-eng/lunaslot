from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.database import Base, SessionLocal, engine
from app import models
from app.routes import auth, consultations, creneaux, medecin, medecins, patients, planning, rendez_vous
from app.services.exceptions import ErreurMetier
from app.services.generation_creneaux import generer_creneaux_manquants


@asynccontextmanager
async def cycle_de_vie(application: FastAPI):
    if settings.creer_tables:
        Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        nombre = generer_creneaux_manquants(db)
        print(f"[LunaSlot] {nombre} créneaux générés pour les 8 prochaines semaines")
        yield
    finally:
        db.close()


app = FastAPI(
    title="LunaSlot",
    description="LunaSlot — plateforme web d'allocation de créneaux médicaux",
    lifespan=cycle_de_vie,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(ErreurMetier)
async def gerer_erreur_metier(request: Request, erreur: ErreurMetier):
    return JSONResponse(status_code=erreur.code_http, content={"detail": erreur.message})


app.include_router(auth.router)
app.include_router(medecins.router)
app.include_router(rendez_vous.router)
app.include_router(planning.router)
app.include_router(creneaux.router)
app.include_router(patients.router)
app.include_router(medecin.router)
app.include_router(consultations.router)
