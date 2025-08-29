from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr
from datetime import datetime
from backend.utils.file_ops import append_jsonl

router = APIRouter(prefix="/contact", tags=["Contact"])

class ContactForm(BaseModel):
    name: str
    email: EmailStr
    message: str

@router.post("/")
def submit_contact(form: ContactForm):
    data = form.dict()
    data["timestamp"] = datetime.utcnow().isoformat()
    append_jsonl("backend/data/submissions.jsonl", data)
    return {"message": "Contact form submitted successfully"}
