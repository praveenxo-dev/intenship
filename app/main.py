from fastapi import FastAPI

app = FastAPI(title="project-intenship")


@app.get("/")
def root():
    return {"status": "ok"}
