from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from auth import get_current_user
from db import rfps_collection
from services.document_parser import extract_text_from_pdf, chunk_text
from services.embedding_service import store_rfp_chunks
from models import RFPUploadResponse, RFPItem
import tempfile
import os
from datetime import datetime

router = APIRouter(prefix="/rfp", tags=["rfp"])

@router.post("/upload", response_model=RFPUploadResponse)
async def upload_rfp(
    file: UploadFile = File(...),
    user_id: str = Depends(get_current_user)
):
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")

    # Save uploaded file temporarily
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        content = await file.read()
        tmp.write(content)
        tmp_path = tmp.name

    try:
        # Parse PDF
        text = extract_text_from_pdf(tmp_path)
        chunks = chunk_text(text)

        # Store RFP metadata in MongoDB
        rfp_doc = {
            "user_id": user_id,
            "filename": file.filename,
            "uploaded_at": datetime.utcnow().isoformat(),
            "status": "processing",
            "chunk_count": len(chunks)
        }
        result = rfps_collection.insert_one(rfp_doc)
        rfp_id = str(result.inserted_id)

        # Store chunks in Pinecone
        store_rfp_chunks(rfp_id, chunks)

        # Update status
        rfps_collection.update_one({"_id": result.inserted_id}, {"$set": {"status": "ready"}})

        return RFPUploadResponse(id=rfp_id, filename=file.filename, message="RFP uploaded and processed")
    finally:
        os.unlink(tmp_path)

@router.get("/list", response_model=list[RFPItem])
async def list_rfps(user_id: str = Depends(get_current_user)):
    rfps = rfps_collection.find({"user_id": user_id}).sort("uploaded_at", -1)
    items = []
    for rfp in rfps:
        items.append(RFPItem(
            id=str(rfp["_id"]),
            filename=rfp["filename"],
            uploaded_at=rfp["uploaded_at"],
            status=rfp["status"]
        ))
    return items