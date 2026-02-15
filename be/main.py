from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes import auth, rfp, proposal

app = FastAPI(title="RFP Agent System")

# CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(rfp.router)
app.include_router(proposal.router)

@app.get("/")
def root():
    return {"message": "RFP Agent API is running"}