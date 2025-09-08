#!/usr/bin/env python3
"""
Database seeding script for URL Shortener application
Creates sample organization and user for testing
"""

import asyncio
import os
import sys
from datetime import datetime

# Add the backend directory to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

from motor.motor_asyncio import AsyncIOMotorClient
from app.core.config import settings
from app.core.security import get_password_hash


async def seed_database():
    """Seed database with sample data"""
    print("🌱 Seeding database...")
    
    # Connect to MongoDB
    client = AsyncIOMotorClient(settings.MONGODB_URL)
    db = client[settings.DATABASE_NAME]
    
    # Create sample organization
    org_data = {
        "name": "Demo Organization",
        "slug": "demo-org",
        "description": "Demo organization for testing",
        "website": "https://example.com",
        "is_active": True,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    
    # Check if organization already exists
    existing_org = await db.organizations.find_one({"slug": "demo-org"})
    if existing_org:
        print("📋 Demo organization already exists")
        org_id = existing_org["_id"]
    else:
        result = await db.organizations.insert_one(org_data)
        org_id = result.inserted_id
        print("✅ Created demo organization")
    
    # Create sample user
    user_data = {
        "email": "admin@demo.com",
        "full_name": "Demo Admin",
        "role": "admin",
        "organization_id": org_id,
        "hashed_password": get_password_hash("password123"),
        "is_active": True,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    
    # Check if user already exists
    existing_user = await db.users.find_one({
        "email": "admin@demo.com",
        "organization_id": org_id
    })
    
    if existing_user:
        print("👤 Demo user already exists")
    else:
        await db.users.insert_one(user_data)
        print("✅ Created demo user")
    
    print("\n🎉 Database seeded successfully!")
    print("\nDemo credentials:")
    print("  Email: admin@demo.com")
    print("  Password: password123")
    print("  Organization: Demo Organization")
    
    client.close()


if __name__ == "__main__":
    asyncio.run(seed_database())