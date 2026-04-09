from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.routers import replay, models, chat

app = FastAPI(
    title="Formula 1 PitWall AI Engine", 
    description="Asynchronous Backend serving F1 Bayesian telemetry & WebSockets",
    version="1.0.0"
)

# Mandatory CORS bypassing allowing independent Next.js UI integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(replay.router, prefix="/api/replay", tags=["Live Replay"])
app.include_router(models.router, prefix="/api/models", tags=["ML Inferences"])
app.include_router(chat.router, prefix="/api/chat", tags=["RAG Strategist"])

@app.get("/")
def read_root():
    return {"status": "PitWall AI Engine Operational. WebSockets standing by."}
