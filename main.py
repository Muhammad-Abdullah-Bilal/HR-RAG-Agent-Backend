import os
import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from langchain_core.messages import HumanMessage, AIMessage
from agent import run_agent, DEPARTMENTS, get_threads_list, get_thread_history

app = FastAPI(title="ABC Solutions HR RAG Agent API")

# Add CORS Middleware to allow Next.js frontend to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, lock this down to http://localhost:3000
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatMessage(BaseModel):
    role: str # "user" or "assistant"
    content: str

class ChatRequest(BaseModel):
    message: str
    department: Optional[str] = "Auto"
    thread_id: Optional[str] = "default_session"
    history: Optional[List[ChatMessage]] = []

class DocumentResponse(BaseModel):
    content: str
    metadata: Dict[str, Any]

class ChatResponse(BaseModel):
    response: str
    classified_department: str
    retrieved_docs: List[DocumentResponse]

@app.get("/api/departments")
def get_departments():
    return {
        "departments": DEPARTMENTS,
        "descriptions": {
            "HR": "Leave policies, parental leave, code of conduct, performance appraisals",
            "IT": "Workstation allocations, password policy, VPN remote access, software licenses",
            "Finance": "Payroll schedule, expense reimbursements, travel accommodation, expense thresholds",
            "Marketing": "Brand style system, social media guidelines, PR media relations, sales materials",
            "Operations": "Office entry hours, workspace health and safety, meeting room bookings, facility requests"
        }
    }

@app.post("/api/chat", response_model=ChatResponse)
def chat_endpoint(request: ChatRequest):
    if not request.message:
        raise HTTPException(status_code=400, detail="Message query cannot be empty.")
        
    # Resolve the selected department filter
    dept = request.department or "Auto"
    if dept not in DEPARTMENTS and dept != "Auto":
        dept = "Auto"
        
    thread_id = request.thread_id or "default_session"
        
    try:
        result = run_agent(
            query=request.message,
            selected_department=dept,
            thread_id=thread_id
        )
        return ChatResponse(
            response=result["response"],
            classified_department=result["classified_department"],
            retrieved_docs=[
                DocumentResponse(content=doc["content"], metadata=doc["metadata"])
                for doc in result["retrieved_docs"]
            ]
        )
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Agent execution failed: {str(e)}")

@app.get("/api/threads")
def list_threads():
    try:
        threads = get_threads_list()
        return {"threads": threads}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch threads: {str(e)}")

@app.get("/api/history/{thread_id}")
def get_history(thread_id: str):
    try:
        history = get_thread_history(thread_id)
        return history
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch history for thread {thread_id}: {str(e)}")

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
