
from fastapi import FastAPI

app = FastAPI(
    title="Docker FastAPI Application",
    description="FastAPI application with Docker and PostgreSQL",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "FastAPI application is running!",
        "status": "success"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}
