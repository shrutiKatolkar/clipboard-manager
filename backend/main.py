from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

import models
import schemas
import crud
from database import engine, get_db

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Clipboard Manager API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/clips", response_model=schemas.ClipResponse)
def add_clip(clip: schemas.ClipCreate, db: Session = Depends(get_db)):
    return crud.create_clip(db, clip)


@app.get("/clips", response_model=list[schemas.ClipResponse])
def list_clips(search: str = "", db: Session = Depends(get_db)):
    return crud.get_all_clips(db, search)


@app.patch("/clips/{clip_id}/pin", response_model=schemas.ClipResponse)
def pin_clip(clip_id: int, db: Session = Depends(get_db)):
    return crud.toggle_pin(db, clip_id)


@app.delete("/clips/{clip_id}")
def remove_clip(clip_id: int, db: Session = Depends(get_db)):
    crud.delete_clip(db, clip_id)
    return {"status": "deleted"}


@app.delete("/clips")
def clear_history(db: Session = Depends(get_db)):
    crud.clear_all(db)
    return {"status": "cleared"}