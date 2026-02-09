import asyncio
from database import engine, AsyncSessionLocal
from models import Base, User
import auth  #hash
import os
from dotenv import load_dotenv

async def init_db():
    load_dotenv()
    print("database starting")

    # tables
    async with engine.begin() as conn:
        
        print(" Tables crearing")
        await conn.run_sync(Base.metadata.create_all)

    # seeding
    async with AsyncSessionLocal() as session:
        print("🔑 Süper Admin hesabı kontrol ediliyor...")
        
        # admin check
        from sqlalchemy import select
        result = await session.execute(select(User).where(User.role == "admin"))
        existing_admin = result.scalars().first()

        if not existing_admin:
            print("there is no admin .. creating")
            admin_password = os.getenv("ADMIN_PASSWORD", "default")
            hashed_password = auth.get_password_hash(admin_password) 
            
            new_admin = User(
                full_name="manager",
                email="admin@school.com",
                password=hashed_password,
                role="admin"
            )
            
            session.add(new_admin)
            await session.commit()
            print("✅ Admin created: admin@school.com ")
        else:
            print("ℹ️  Admin already created.")

    

if __name__ == "__main__":
    asyncio.run(init_db())