import os
import shutil
from fastapi import APIRouter, UploadFile, File, HTTPException
from app.schemas.payload import QueryRequest, QueryResponse
from app.services.ocr_service import process_file_for_rag
from app.services.vector_service import store_vectors, retrieve_context
from app.services.agent_service import run_analysis_crew
from app.core.config import settings

router = APIRouter()


# 1. Health Check Endpoint
@router.get("/")
async def root():
    return {"message": "IDP Engine API is running"}


# 2. Ingestion Endpoint
@router.post("/ingest")
async def ingest_document(file: UploadFile = File(...)):
    if file.filename is None or not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files allowed.")

    # Ensure the directory exists before saving the file
    os.makedirs(settings.temp_dir, exist_ok=True)

    temp_path = os.path.join(settings.temp_dir, str(file.filename))

    with open(temp_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        chunks = process_file_for_rag(temp_path)
        store_vectors(chunks)
        return {"status": "success", "message": f"Processed {len(chunks)} chunks and stored in Qdrant."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)


# 3. Analysis Endpoint
@router.post("/analyze", response_model=QueryResponse)
async def analyze_document(req: QueryRequest):
    try:
        context = retrieve_context(req.query)

        if not context:
            raise HTTPException(status_code=404, detail="No relevant context found in memory.")

        final_analysis = run_analysis_crew(context, req.query)
        return QueryResponse(query=req.query, analysis=final_analysis)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))