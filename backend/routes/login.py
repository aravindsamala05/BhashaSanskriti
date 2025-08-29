from fastapi import APIRouter

router = APIRouter(prefix="/login", tags=["Login"])

@router.get("/")
def login_home():
    return {"message": "Login route working"}
