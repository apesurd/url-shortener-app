from typing import Optional, List
from bson import ObjectId
from datetime import datetime
import shortuuid
import re

from app.core.database import get_database
from app.core.config import settings
from app.models.url import Url, UrlCreate, UrlUpdate, UrlResponse, UrlClick


class UrlService:
    def __init__(self):
        self.url_collection = "urls"
        self.click_collection = "url_clicks"
    
    async def get_url_collection(self):
        db = await get_database()
        return db[self.url_collection]
    
    async def get_click_collection(self):
        db = await get_database()
        return db[self.click_collection]
    
    def _generate_short_code(self, length: int = None) -> str:
        """Generate a unique short code"""
        if length is None:
            length = settings.SHORT_URL_LENGTH
        return shortuuid.ShortUUID().random(length=length)
    
    def _validate_custom_code(self, code: str) -> bool:
        """Validate custom short code format"""
        return bool(re.match(r'^[a-zA-Z0-9_-]+$', code))
    
    async def _is_short_code_available(self, short_code: str, organization_id: str) -> bool:
        """Check if short code is available within organization"""
        collection = await self.get_url_collection()
        existing = await collection.find_one({
            "short_code": short_code,
            "organization_id": ObjectId(organization_id)
        })
        return existing is None
    
    async def create_url(self, url_create: UrlCreate, user_id: str, organization_id: str) -> Url:
        """Create a shortened URL with organization isolation"""
        collection = await self.get_url_collection()
        
        # Handle custom short code
        if url_create.custom_short_code:
            if not self._validate_custom_code(url_create.custom_short_code):
                raise ValueError("Invalid custom short code format")
            
            if not await self._is_short_code_available(url_create.custom_short_code, organization_id):
                raise ValueError("Custom short code already exists")
            
            short_code = url_create.custom_short_code
        else:
            # Generate unique short code
            attempts = 0
            while attempts < 10:
                short_code = self._generate_short_code()
                if await self._is_short_code_available(short_code, organization_id):
                    break
                attempts += 1
            else:
                raise ValueError("Unable to generate unique short code")
        
        # Create URL document
        url_data = url_create.dict()
        del url_data["custom_short_code"]
        url_data.update({
            "short_code": short_code,
            "user_id": ObjectId(user_id),
            "organization_id": ObjectId(organization_id),
            "click_count": 0,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        })
        
        result = await collection.insert_one(url_data)
        url_data["_id"] = result.inserted_id
        
        return Url(**url_data)
    
    async def get_url_by_short_code(self, short_code: str, organization_id: str) -> Optional[Url]:
        """Get URL by short code with organization isolation"""
        collection = await self.get_url_collection()
        
        url_doc = await collection.find_one({
            "short_code": short_code,
            "organization_id": ObjectId(organization_id),
            "is_active": True
        })
        
        if not url_doc:
            return None
        
        # Check if URL is expired
        if url_doc.get("expires_at") and url_doc["expires_at"] < datetime.utcnow():
            return None
        
        return Url(**url_doc)
    
    async def get_user_urls(self, user_id: str, organization_id: str, skip: int = 0, limit: int = 100) -> List[UrlResponse]:
        """Get URLs created by a user with organization isolation"""
        collection = await self.get_url_collection()
        
        cursor = collection.find({
            "user_id": ObjectId(user_id),
            "organization_id": ObjectId(organization_id)
        }).sort("created_at", -1).skip(skip).limit(limit)
        
        urls = []
        async for url_doc in cursor:
            url_response = UrlResponse(**url_doc)
            url_response.short_url = f"{settings.BASE_URL}/{url_doc['short_code']}"
            urls.append(url_response)
        
        return urls
    
    async def update_url(self, url_id: str, user_id: str, organization_id: str, url_update: UrlUpdate) -> Optional[UrlResponse]:
        """Update URL with user and organization isolation"""
        collection = await self.get_url_collection()
        
        update_data = {k: v for k, v in url_update.dict().items() if v is not None}
        if not update_data:
            return await self.get_url_by_id(url_id, user_id, organization_id)
        
        update_data["updated_at"] = datetime.utcnow()
        
        result = await collection.update_one(
            {
                "_id": ObjectId(url_id),
                "user_id": ObjectId(user_id),
                "organization_id": ObjectId(organization_id)
            },
            {"$set": update_data}
        )
        
        if result.modified_count == 0:
            return None
        
        return await self.get_url_by_id(url_id, user_id, organization_id)
    
    async def get_url_by_id(self, url_id: str, user_id: str, organization_id: str) -> Optional[UrlResponse]:
        """Get URL by ID with user and organization isolation"""
        collection = await self.get_url_collection()
        
        url_doc = await collection.find_one({
            "_id": ObjectId(url_id),
            "user_id": ObjectId(user_id),
            "organization_id": ObjectId(organization_id)
        })
        
        if not url_doc:
            return None
        
        url_response = UrlResponse(**url_doc)
        url_response.short_url = f"{settings.BASE_URL}/{url_doc['short_code']}"
        return url_response
    
    async def record_click(self, url_id: str, organization_id: str, ip_address: str = None, user_agent: str = None, referrer: str = None):
        """Record a click on a URL"""
        url_collection = await self.get_url_collection()
        click_collection = await self.get_click_collection()
        
        # Increment click count
        await url_collection.update_one(
            {"_id": ObjectId(url_id)},
            {"$inc": {"click_count": 1}}
        )
        
        # Record click details
        click_data = {
            "url_id": ObjectId(url_id),
            "organization_id": ObjectId(organization_id),
            "ip_address": ip_address,
            "user_agent": user_agent,
            "referrer": referrer,
            "clicked_at": datetime.utcnow()
        }
        
        await click_collection.insert_one(click_data)
    
    async def delete_url(self, url_id: str, user_id: str, organization_id: str) -> bool:
        """Delete URL with user and organization isolation"""
        collection = await self.get_url_collection()
        
        result = await collection.delete_one({
            "_id": ObjectId(url_id),
            "user_id": ObjectId(user_id),
            "organization_id": ObjectId(organization_id)
        })
        
        return result.deleted_count > 0