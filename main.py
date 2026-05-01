from fastapi import FastAPI 
from utils.db import Base , engine
from auth.router import auth_router , profile_router

app = FastAPI()

Base.metadata.create_all(bind=engine)

app.include_router(auth_router, prefix="/auth", tags=["Auth"])
app.include_router(profile_router, prefix="/profile", tags=["Profile"])

@app.get("/")
def home():
    return {"message": "Matrimonial is running"}