import asyncio
import os
from backend.database import init_db
from backend.models import (
    Destination, Tour, User, UserRole, Visitor, Booking, 
    KnowledgeBase, ChatLog, GalleryImage
)
from backend.auth import get_password_hash
import json

async def clear_all_data():
    print("⚠️  Clearing all data from database...")
    await Destination.delete_all()
    await Tour.delete_all()
    await Booking.delete_all()
    await Visitor.delete_all()
    await ChatLog.delete_all()
    await GalleryImage.delete_all()
    await User.delete_all()
    await KnowledgeBase.delete_all()
    print("✅ All data cleared.")

async def seed_admin():
    print("👤 Seeding Admin User...")
    # Use a real hash or the helper
    hashed_password = get_password_hash("admin123") 
    admin = User(name="Admin User", email="admin@njp.com", password_hash=hashed_password, role=UserRole.ADMIN)
    await admin.create()
    print("✅ Admin User created: admin@njp.com / admin123")

async def seed_chatbot_kb():
    print("🤖 Seeding Chatbot Knowledge Base...")
    
    # Path is now relative to the project root
    kb_path = os.path.join('backend', 'data', 'chatbot_kb.json')
    if not os.path.exists(kb_path):
        # Fallback for manual scripts running from different dirs
        kb_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'chatbot_kb.json')

    if os.path.exists(kb_path):
        with open(kb_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        for item in data['knowledge_base']:
            kb_entry = KnowledgeBase(
                category=item['category'],
                keywords=','.join(item['keywords']),
                question=item['question'],
                answer=item['answer'],
                is_active=item.get('is_active', True)
            )
            await kb_entry.create()
        print(f"✅ Chatbot KB seeded with {len(data['knowledge_base'])} items.")
    else:
        print("⚠️  Chatbot KB file not found.")

async def reset_for_production():
    print("🚀 Starting Production Reset...")
    await clear_all_data()
    await seed_admin()
    await seed_chatbot_kb()
    print("🎉 Database is ready for production!")

if __name__ == "__main__":
    async def main():
        await init_db()
        await reset_for_production()
    asyncio.run(main())
