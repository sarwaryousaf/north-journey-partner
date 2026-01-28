import json
import os
import asyncio
from datetime import datetime, timedelta
import random
from backend.database import init_db
from backend.models import (
    Destination, Tour, TourPackageType, 
    User, UserRole, Visitor, Booking, BookingStatus, 
    KnowledgeBase, GalleryImage
)
from backend.auth import get_password_hash

async def seed_destinations():
    if await Destination.count() > 0:
        return
    
    destinations = [
        Destination(name="Hunza Valley", description="A mountainous valley in the Gilgit-Baltistan region of Pakistan.", best_season="April to October", images="https://placehold.co/800x600"),
        Destination(name="Skardu", description="The gateway to the highest peaks in the world, including K2.", best_season="June to September", images="https://placehold.co/800x600"),
        Destination(name="Fairy Meadows", description="A lush green grassland with breathtaking views of Nanga Parbat.", best_season="May to September", images="https://placehold.co/800x600"),
    ]
    for dest in destinations:
        await dest.create()

async def seed_tours():
    if await Tour.count() > 0:
        return
    
    hunza = await Destination.find_one(Destination.name == "Hunza Valley")
    if hunza:
        tours = [
            Tour(destination_id=str(hunza.id), title="Hunza Cultural Tour", package_type=TourPackageType.CULTURAL, price=50000, duration="5 Days", description="Explore historical forts and local markets."),
            Tour(destination_id=str(hunza.id), title="Hunza Luxury Trip", package_type=TourPackageType.LUXURY, price=120000, duration="7 Days", description="Premium stay with scenic views."),
        ]
        for tour in tours:
            await tour.create()

async def seed_admin():
    if await User.find(User.role == UserRole.ADMIN).count() > 0:
        return
    
    # Use a real hash or the helper
    hashed_password = get_password_hash("admin123") 
    admin = User(name="Admin User", email="admin@njp.com", password_hash=hashed_password, role=UserRole.ADMIN)
    await admin.create()

async def seed_chatbot_kb():
    await KnowledgeBase.delete_all()
    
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

async def seed_analytics():
    await Visitor.delete_all()
    
    pages = ["/", "/index.html", "/tours.html", "/destinations.html", "/booking.html", "/about.html"]
    for i in range(100):
        v = Visitor(
            ip_address=f"192.168.1.{random.randint(1, 255)}",
            page_visited=random.choice(pages),
            visit_time=datetime.utcnow() - timedelta(days=random.randint(0, 30))
        )
        await v.create()

async def seed_all():
    print("🌱 Starting database seeding...")
    await seed_destinations()
    await seed_tours()
    await seed_admin()
    await seed_chatbot_kb()
    await seed_analytics()
    print("✅ Database seeding completed!")

if __name__ == "__main__":
    async def main():
        await init_db()
        await seed_all()
    asyncio.run(main())
