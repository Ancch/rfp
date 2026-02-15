from fastapi import APIRouter, Depends, HTTPException
from auth import get_current_user
from db import rfps_collection, proposals_collection
from services.embedding_service import retrieve_relevant_chunks
from services.groq_service import (
    analyze_requirements,
    propose_technical_solution,
    estimate_pricing,
    compile_proposal
)
from models import ProposalGenerateRequest, ProposalResponse
from datetime import datetime
from bson.objectid import ObjectId

router = APIRouter(prefix="/proposal", tags=["proposal"])

@router.post("/generate", response_model=ProposalResponse)
async def generate_proposal(
    req: ProposalGenerateRequest,
    user_id: str = Depends(get_current_user)
):
    # Verify RFP exists and belongs to user
    rfp = rfps_collection.find_one({"_id": ObjectId(req.rfp_id), "user_id": user_id})
    if not rfp:
        raise HTTPException(status_code=404, detail="RFP not found")

    # Retrieve relevant chunks from the RFP
    context_chunks = retrieve_relevant_chunks("key requirements and constraints", rfp_id=req.rfp_id, top_k=10)
    context = "\n\n".join(context_chunks)

    # Step 1: Requirement Analysis
    requirements = analyze_requirements(context)

    # Step 2: Technical Mapping
    technical = propose_technical_solution(requirements, context)

    # Step 3: Pricing Estimation
    pricing = estimate_pricing(technical, context)

    # Step 4: Compile Proposal
    final_proposal = compile_proposal(requirements, technical, pricing, context)

    # Save to DB
    proposal_doc = {
        "user_id": user_id,
        "rfp_id": req.rfp_id,
        "content": final_proposal,
        "created_at": datetime.utcnow().isoformat()
    }
    result = proposals_collection.insert_one(proposal_doc)

    return ProposalResponse(
        id=str(result.inserted_id),
        rfp_id=req.rfp_id,
        content=final_proposal,
        created_at=proposal_doc["created_at"]
    )

@router.get("/{proposal_id}", response_model=ProposalResponse)
async def get_proposal(proposal_id: str, user_id: str = Depends(get_current_user)):
    proposal = proposals_collection.find_one({"_id": ObjectId(proposal_id), "user_id": user_id})
    if not proposal:
        raise HTTPException(status_code=404, detail="Proposal not found")
    return ProposalResponse(
        id=str(proposal["_id"]),
        rfp_id=proposal["rfp_id"],
        content=proposal["content"],
        created_at=proposal["created_at"]
    )