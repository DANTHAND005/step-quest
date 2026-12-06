from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .api import router
from .db import init_db


@asynccontextmanager
async def lifespan(app):
    init_db()
    yield


app = FastAPI(title="Step Quest", lifespan=lifespan)
app.include_router(router)

app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"(http://(localhost|127\.0\.0\.1|192\.168\.\d+\.\d+|10\.\d+\.\d+\.\d+|100\.\d+\.\d+\.\d+):\d+|https://danthand005\.github\.io)",
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(ValueError)
def bad_input(request: Request, error: ValueError):
    return JSONResponse(status_code=400, content={"detail": str(error)})
