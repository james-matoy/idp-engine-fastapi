from fastapi import FastAPI
from app.api.routes import router
from app.core.config import settings

# 1. Initialize the app with centralized settings
app = FastAPI(
    title=settings.project_name,
    version=settings.project_version,
    description="Intelligent Document Processing (IDP) Engine"
)

# 2. Include the router
app.include_router(router, prefix="/api/v1")

@app.get("/")
async def root():
    return {"message": "IDP Engine is up and running! Visit /docs for API documentation."}

# 3. Local execution block for development
if __name__ == "__main__":
    import uvicorn
    # This lets you run the app with 'python app/main.py'
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)