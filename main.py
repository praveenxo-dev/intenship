from fastapi import FastAPI

from app.api.routes import router

app = FastAPI()


@app.get("/")
async def root_check():
    return {"message": "hello world"}


app.include_router(router)
