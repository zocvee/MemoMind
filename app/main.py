from fastapi import FastAPI
from app.routers import health
from app.routers.document import router as document_router
from app.routers.user import router as user_router

app = FastAPI(title="MemoMind")
app.include_router(user_router)
app.include_router(document_router)
app.include_router(health.router)

@app.get("/")
def root():
    return {"message": "Welcome to MemoMind"}
