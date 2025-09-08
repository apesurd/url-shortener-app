from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def get_users():
    """Placeholder for user management"""
    return {"message": "User endpoints to be implemented"}