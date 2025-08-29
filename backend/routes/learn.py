from fastapi import APIRouter

router = APIRouter(prefix="/learn", tags=["Learn"])

@router.get("/")
def learn_home():
    return {"message": "Learn route working"}
