"""FastAPI entry point serving the Noor Al-Ilm frontend UI and Islamic Agent API."""

from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from src.Routes import user_routes

BASE_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = BASE_DIR / "src" / "temp"

app = FastAPI(
    title="نور العلم | Noor Al-Ilm Islamic Agent API",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount agent API & legacy question routes
app.include_router(user_routes.api_router)
app.include_router(user_routes.router)

# Serve static frontend assets from src/temp
FRONTEND_DIR.mkdir(parents=True, exist_ok=True)
app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")


@app.get("/", include_in_schema=False)
async def serve_frontend() -> FileResponse:
    return FileResponse(FRONTEND_DIR / "index.html")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=True)
