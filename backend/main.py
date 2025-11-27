from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from database import engine, Base
from routes import auth, diagrams, payments, admin, promo
import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="DiagramVerse AI", version="1.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health_check():
    return {"status": "ok", "message": "DiagramVerse AI is running"}

# Include routers
app.include_router(auth.router)
app.include_router(diagrams.router)
app.include_router(payments.router)
app.include_router(admin.router)
app.include_router(promo.router)

# Serve frontend (must be last to not override API routes)
frontend_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "frontend")
print(f"Serving frontend from: {frontend_path}")
app.mount("/", StaticFiles(directory=frontend_path, html=True), name="frontend")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
