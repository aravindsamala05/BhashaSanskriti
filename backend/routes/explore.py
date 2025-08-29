from fastapi import APIRouter

router = APIRouter(prefix="/explore", tags=["Explore"])

@router.get("/")
def explore_home():
    return {"message": "Explore route working"}
