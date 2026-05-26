from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routers import ai, lore, rules, session, campaign, character, maps, tables, factions, calendar, relationships, oracle, vault_templates, world, dungeon


@asynccontextmanager
async def lifespan(app: FastAPI):
    from db import init_db
    await init_db()
    yield


app = FastAPI(
    title="Sanctum",
    version="0.1.0",
    description="Solo RPG Assistant backend",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(campaign.router, prefix="/campaigns", tags=["campaigns"])
app.include_router(character.router, prefix="/characters", tags=["characters"])
app.include_router(session.router, prefix="/sessions", tags=["sessions"])
app.include_router(ai.router, prefix="/ai", tags=["ai"])
app.include_router(lore.router, prefix="/lore", tags=["lore"])
app.include_router(rules.router, prefix="/rules", tags=["rules"])
app.include_router(maps.router, prefix="/maps", tags=["maps"])
app.include_router(tables.router, prefix="/tables", tags=["tables"])
app.include_router(factions.router, prefix="/factions", tags=["factions"])
app.include_router(calendar.router, prefix="/calendar", tags=["calendar"])
app.include_router(relationships.router, prefix="/relationships", tags=["relationships"])
app.include_router(oracle.router, prefix="/oracle", tags=["oracle"])
app.include_router(vault_templates.router, prefix="/vault-templates", tags=["vault-templates"])
app.include_router(world.router, prefix="/world", tags=["world"])
app.include_router(dungeon.router, prefix="/dungeon", tags=["dungeon"])


@app.get("/health")
async def health():
    return {"status": "ok", "service": "sanctum"}
