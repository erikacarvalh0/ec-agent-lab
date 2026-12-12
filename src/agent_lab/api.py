"""Read API. Endpoints for rounds and runs arrive in AL-15."""

from fastapi import FastAPI

from agent_lab import __version__

app = FastAPI(title="EC Agent Lab", version=__version__)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "version": __version__}
