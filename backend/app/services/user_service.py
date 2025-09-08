from typing import Optional
from bson import ObjectId
from datetime import datetime

from app.core.database import get_database
from app.core.security import verify_password, get_password_hash
from app.models.user import User, UserCreate, UserUpdate, UserResponse


class UserService:
    def __init__(self):
        self.collection_name = "users"
    
    async def get_collection(self):
        db = await get_database()
        return db[self.collection_name]
    
    async def create_user(self, user_create: UserCreate) -> User:
        """Create a new user"""
        collection = await self.get_collection()
        
        # Check if user already exists
        existing_user = await collection.find_one({
            "email": user_create.email,
            "organization_id": user_create.organization_id
        })
        
        if existing_user:
            raise ValueError("User already exists")
        
        # Create user document
        user_data = user_create.dict()
        user_data["hashed_password"] = get_password_hash(user_create.password)
        del user_data["password"]
        user_data["created_at"] = datetime.utcnow()
        user_data["updated_at"] = datetime.utcnow()
        
        result = await collection.insert_one(user_data)
        user_data["_id"] = result.inserted_id
        
        return User(**user_data)
    
    async def authenticate_user(self, email: str, password: str) -> Optional[User]:
        """Authenticate user with email and password"""
        collection = await self.get_collection()
        
        user_doc = await collection.find_one({"email": email, "is_active": True})
        if not user_doc:
            return None
        
        user = User(**user_doc)
        if not verify_password(password, user.hashed_password):
            return None
        
        # Update last login
        await collection.update_one(
            {"_id": user.id},
            {"$set": {"last_login": datetime.utcnow()}}
        )
        
        return user
    
    async def get_user_by_id(self, user_id: str, organization_id: str) -> Optional[UserResponse]:
        """Get user by ID with organization isolation"""
        collection = await self.get_collection()
        
        user_doc = await collection.find_one({
            "_id": ObjectId(user_id),
            "organization_id": ObjectId(organization_id),
            "is_active": True
        })
        
        if not user_doc:
            return None
        
        return UserResponse(**user_doc)
    
    async def update_user(self, user_id: str, organization_id: str, user_update: UserUpdate) -> Optional[UserResponse]:
        """Update user with organization isolation"""
        collection = await self.get_collection()
        
        update_data = {k: v for k, v in user_update.dict().items() if v is not None}
        if not update_data:
            return await self.get_user_by_id(user_id, organization_id)
        
        update_data["updated_at"] = datetime.utcnow()
        
        result = await collection.update_one(
            {"_id": ObjectId(user_id), "organization_id": ObjectId(organization_id)},
            {"$set": update_data}
        )
        
        if result.modified_count == 0:
            return None
        
        return await self.get_user_by_id(user_id, organization_id)