from fastapi import APIRouter

router = APIRouter(prefix="/assist", tags=["Assist"])

@router.get("/")
def assist_home():
    return {"message": "Assist route working"}
