from fastapi import APIRouter
from backend.utils.file_ops import append_jsonl
from datetime import datetime
from pydantic import BaseModel

router = APIRouter(prefix="/contribute", tags=["Contribute"])

class Contribution(BaseModel):
    category: str
    content: str

@router.post("/")
def submit_contribution(data: Contribution):
    record = data.dict()
    record["timestamp"] = datetime.utcnow().isoformat()
    append_jsonl("backend/data/submissions.jsonl", record)
    return {"message": "Contribution submitted successfully"}
