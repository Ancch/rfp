import os
from groq import Groq
from config import GROQ_API_KEY

# Initialize Groq client
client = Groq(api_key=GROQ_API_KEY)

# System prompts for each agent role
SYSTEM_PROMPTS = {
    "requirement": """You are an expert in analyzing Request for Proposal (RFP) documents. 
Your task is to extract all key requirements, deliverables, constraints, and evaluation criteria 
from the provided RFP context. Be thorough and structured. List each requirement as a separate 
bullet point, grouped by category (e.g., Functional, Technical, Compliance, Timeline). 
If any information is missing, note it.""",

    "technical": """You are a senior technical architect. Based on the requirements extracted from an RFP 
and your knowledge of our company's capabilities (Cloud, AI, integrations), propose a high-level 
technical solution. Include architecture, technologies, and implementation approach. 
Be realistic and align with typical enterprise solutions.""",

    "pricing": """You are a pricing expert. Estimate the cost for the proposed technical solution. 
Consider effort (person-months), cloud resources, licenses, and any other costs. 
Provide a rough cost breakdown with ranges. Assume standard market rates.""",

    "proposal": """You are a professional proposal writer. Compile a complete, persuasive proposal 
from the analysis and solution sections. Use formal business language, include an executive summary, 
and structure the document with clear headings. Ensure it addresses all requirements."""
}

def _call_groq(system_prompt: str, user_input: str, context: str = "") -> str:
    """
    Internal function to call Groq API.
    """
    if context:
        user_input = f"Context from RFP:\n{context}\n\nTask: {user_input}"
    
    completion = client.chat.completions.create(
        model="llama3-70b-8192",  # or "mixtral-8x7b-32768"
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_input}
        ],
        temperature=0.2,
        max_tokens=2000
    )
    return completion.choices[0].message.content

def analyze_requirements(context: str) -> str:
    """Step 1: Extract requirements from RFP chunks."""
    return _call_groq(
        SYSTEM_PROMPTS["requirement"],
        "Extract all requirements from the RFP.",
        context
    )

def propose_technical_solution(requirements: str, context: str) -> str:
    """Step 2: Propose technical solution based on requirements."""
    return _call_groq(
        SYSTEM_PROMPTS["technical"],
        f"Based on these requirements, propose a technical solution:\n{requirements}",
        context
    )

def estimate_pricing(technical_solution: str, context: str) -> str:
    """Step 3: Estimate pricing for the technical solution."""
    return _call_groq(
        SYSTEM_PROMPTS["pricing"],
        f"Given the technical solution, estimate the pricing:\n{technical_solution}",
        context
    )

def compile_proposal(requirements: str, technical: str, pricing: str, context: str) -> str:
    """Step 4: Compile final proposal."""
    combined_input = f"""
    Compile a complete proposal with sections:
    - Executive Summary
    - Requirements Analysis
    - Technical Approach
    - Pricing
    - Conclusion

    Requirement Analysis: {requirements}
    Technical Approach: {technical}
    Pricing: {pricing}
    """
    return _call_groq(
        SYSTEM_PROMPTS["proposal"],
        combined_input,
        context
    )