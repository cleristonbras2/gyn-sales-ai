import os
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from app.api.v1.router import router
from app.db import get_db
app=FastAPI(title="GYN Sales AI API",version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:3002,http://127.0.0.1:3002,http://localhost:3003,http://127.0.0.1:3003").split(","),
    allow_origin_regex=os.getenv("CORS_ORIGIN_REGEX", r"https://.*-300[23]\.app\.github\.dev"),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(router,prefix="/api/v1")
@app.get('/health')
def health(db: Session = Depends(get_db)):
    try:
        db.execute(text("select 1"))
        migration = db.execute(text("select version_num from alembic_version")).scalar_one()
    except SQLAlchemyError as exc:
        raise HTTPException(503, "Banco ou migrations indisponíveis") from exc
    return {"status":"ok","database":"ok","migration":migration}
