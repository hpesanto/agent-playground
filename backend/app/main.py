from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import agents, csv_files, executions

app = FastAPI(title="Agent Playground", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(agents.router, prefix="/api/v1")
app.include_router(csv_files.router, prefix="/api/v1")
app.include_router(executions.router, prefix="/api/v1")
