from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routers import ai, lore, rules, session

app = FastAPI(title="Sanctum", version="0.1.0", description="Solo RPG Assistant backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(ai.router, prefix="/ai", tags=["ai"])
app.include_router(lore.router, prefix="/lore", tags=["lore"])
app.include_router(rules.router, prefix="/rules", tags=["rules"])
app.include_router(session.router, prefix="/session", tags=["session"])


@app.get("/health")
async def health():
    return {"status": "ok", "service": "sanctum"}
