from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
import os
from contextlib import asynccontextmanager
from app.database import engine
from sqlmodel import SQLModel

from app.routers import calculator, history

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: create database tables
    SQLModel.metadata.create_all(engine)
    yield
    # Shutdown: (currently empty)

app = FastAPI(title="Mini Calculator API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# # --- Paths to calculator-client ---
# BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# CLIENT_DIR = os.path.join(BASE_DIR, "calculator-client")

# # Serve index.html at "/"
# @app.get("/")
# async def serve_index():
#     return FileResponse(os.path.join(CLIENT_DIR, "index.html"))

# # Serve styles.css at "/styles.css"
# @app.get("/styles.css")
# async def serve_css():
#     return FileResponse(os.path.join(CLIENT_DIR, "styles.css"))

# # Serve index.js at "/index.js"
# @app.get("/index.js")
# async def serve_js():
#     return FileResponse(os.path.join(CLIENT_DIR, "index.js"))

# Include routers
app.include_router(calculator.router)
app.include_router(history.router)