from fastapi import FastAPI
from app.core.config import settings
from app.api.v1.api import api_router
from app.api.v1.endpoints import ws

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json"
)

app.include_router(api_router, prefix=settings.API_V1_STR)
app.include_router(ws.router, tags=["websocket"])

@app.get("/")
def root():
    return {"message": "Welcome to DOT Delivery System Backend"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
