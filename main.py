from fastapi import FastAPI

from api.routes import router


app = FastAPI(title="App")
app.include_router(router, prefix="/api")


@app.get("/")
async def root() -> dict[str, str]:
    return {"message": "App is running"}



