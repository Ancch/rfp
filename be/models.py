from pydantic import BaseModel, Field
from typing import Optional, List

# Auth
class UserSignup(BaseModel):
    username: str
    password: str

class UserSignin(BaseModel):
    username: str
    password: str

class TokenResponse(BaseModel):
    message: str
    token: str
    username: str

# RFP
class RFPUploadResponse(BaseModel):
    id: str
    filename: str
    message: str

class RFPItem(BaseModel):
    id: str
    filename: str
    uploaded_at: str
    status: str

# Proposal
class ProposalGenerateRequest(BaseModel):
    rfp_id: str

class ProposalResponse(BaseModel):
    id: str
    rfp_id: str
    content: str
    created_at: str