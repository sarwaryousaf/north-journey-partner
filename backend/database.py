from motor.motor_asyncio import AsyncIOMotorClient
from beanie import init_beanie
import os
from dotenv import load_dotenv

async def init_db():
    load_dotenv()
    
    # Credentials from user provided connection string
    MONGO_USER = os.getenv("MONGO_USER", "sarwaryousaf71_db_user")
    MONGO_PASSWORD = os.getenv("MONGO_PASSWORD", "dwgCqCBS1Vik7Xhk")
    MONGO_DB = os.getenv("MONGO_DB", "njp_db")
    MONGO_CLUSTER = os.getenv("MONGO_CLUSTER", "cluster0.uqcbqit.mongodb.net") 
    
    if MONGO_CLUSTER:
        MONGO_URL = f"mongodb+srv://{MONGO_USER}:{MONGO_PASSWORD}@{MONGO_CLUSTER}/{MONGO_DB}?retryWrites=true&w=majority"
    else:
        # Fallback or local
        MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017")
        print(f"⚠️  MONGO_CLUSTER not set. Using: {MONGO_URL}")
        print(f"ℹ️  To use Atlas, set MONGO_CLUSTER in .env or provide it.")

    try:
        client = AsyncIOMotorClient(MONGO_URL)
        database = client[MONGO_DB]
        
        # Import models locally to avoid circular imports during initial module loading
        from backend.models import User, Destination, Tour, Booking, KnowledgeBase, ChatLog, Visitor, GalleryImage

        await init_beanie(
            database=database,
            document_models=[
                User,
                Destination,
                Tour,
                Booking,
                KnowledgeBase,
                ChatLog,
                Visitor,
                GalleryImage
            ]
        )
        print(f"✅ Connected to MongoDB at {MONGO_URL.split('@')[-1] if '@' in MONGO_URL else MONGO_URL}")
    except Exception as e:
        print(f"❌ Failed to connect to MongoDB: {e}")
        # We might want to re-raise or handle it, but for now let's print
        raise e
