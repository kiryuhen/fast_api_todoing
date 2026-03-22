from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.requests import Request
from fastapi.exceptions import HTTPException as FastAPIHTTPException

from .db import Base, engine
from .routers.auth import router as auth_router
from .routers.todos import router as todos_router

app = FastAPI(title="Todo List API")

@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)

@app.exception_handler(FastAPIHTTPException)
async def http_exception_handler(request: Request, exc: FastAPIHTTPException):
    if isinstance(exc.detail, str):
        return JSONResponse(status_code=exc.status_code, content={'message':exc.detail})
    return JSONResponse(status_code=exc.status_code, content={'detail':exc.detail})

app.include_router(auth_router)
app.include_router(todos_router)
