from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.responses import RedirectResponse
from typing import List

from app.api.v1.endpoints.auth import get_current_user
from app.models.user import UserResponse
from app.models.url import UrlCreate, UrlUpdate, UrlResponse
from app.services.url_service import UrlService

router = APIRouter()


@router.post("/", response_model=UrlResponse)
async def create_url(
    url_create: UrlCreate,
    current_user: UserResponse = Depends(get_current_user)
):
    """Create a new shortened URL"""
    url_service = UrlService()
    
    try:
        url = await url_service.create_url(
            url_create, 
            str(current_user.id), 
            current_user.organization_id
        )
        
        # Convert to response format
        url_response = UrlResponse(**url.dict())
        url_response.short_url = f"http://localhost:3000/{url.short_code}"
        
        return url_response
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/", response_model=List[UrlResponse])
async def get_user_urls(
    skip: int = 0,
    limit: int = 100,
    current_user: UserResponse = Depends(get_current_user)
):
    """Get URLs created by the current user"""
    url_service = UrlService()
    return await url_service.get_user_urls(
        str(current_user.id), 
        current_user.organization_id, 
        skip, 
        limit
    )


@router.get("/{url_id}", response_model=UrlResponse)
async def get_url(
    url_id: str,
    current_user: UserResponse = Depends(get_current_user)
):
    """Get a specific URL by ID"""
    url_service = UrlService()
    url = await url_service.get_url_by_id(
        url_id, 
        str(current_user.id), 
        current_user.organization_id
    )
    
    if not url:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="URL not found"
        )
    
    return url


@router.put("/{url_id}", response_model=UrlResponse)
async def update_url(
    url_id: str,
    url_update: UrlUpdate,
    current_user: UserResponse = Depends(get_current_user)
):
    """Update a URL"""
    url_service = UrlService()
    url = await url_service.update_url(
        url_id, 
        str(current_user.id), 
        current_user.organization_id, 
        url_update
    )
    
    if not url:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="URL not found"
        )
    
    return url


@router.delete("/{url_id}")
async def delete_url(
    url_id: str,
    current_user: UserResponse = Depends(get_current_user)
):
    """Delete a URL"""
    url_service = UrlService()
    success = await url_service.delete_url(
        url_id, 
        str(current_user.id), 
        current_user.organization_id
    )
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="URL not found"
        )
    
    return {"message": "URL deleted successfully"}