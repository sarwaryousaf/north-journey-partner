import json
import os
from datetime import datetime, timedelta
import random
from sqlalchemy.orm import Session
from backend.database import SessionLocal
from backend.models import (
    Destination, Tour, TourPackageType, 
    User, UserRole, Visitor, Booking, BookingStatus, 
    KnowledgeBase, GalleryImage
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def seed_destinations():
    db = SessionLocal()
    if db.query(Destination).count() > 0:
        db.close()
        return
    
    destinations = [
        Destination(name="Hunza Valley", description="A mountainous valley in the Gilgit-Baltistan region of Pakistan.", best_season="April to October", images="https://placehold.co/800x600"),
        Destination(name="Skardu", description="The gateway to the highest peaks in the world, including K2.", best_season="June to September", images="https://placehold.co/800x600"),
        Destination(name="Fairy Meadows", description="A lush green grassland with breathtaking views of Nanga Parbat.", best_season="May to September", images="https://placehold.co/800x600"),
    ]
    db.add_all(destinations)
    db.commit()
    db.close()

def seed_tours():
    db = SessionLocal()
    if db.query(Tour).count() > 0:
        db.close()
        return
    
    hunza = db.query(Destination).filter(Destination.name == "Hunza Valley").first()
    if hunza:
        tours = [
            Tour(destination_id=hunza.id, title="Hunza Cultural Tour", package_type=TourPackageType.CULTURAL, price=50000, duration="5 Days", description="Explore historical forts and local markets."),
            Tour(destination_id=hunza.id, title="Hunza Luxury Trip", package_type=TourPackageType.LUXURY, price=120000, duration="7 Days", description="Premium stay with scenic views."),
        ]
        db.add_all(tours)
        db.commit()
    db.close()

def seed_admin():
    db = SessionLocal()
    if db.query(User).filter(User.role == UserRole.ADMIN).count() > 0:
        db.close()
        return
    
    admin = User(name="Admin User", email="admin@njp.com", password_hash="scrypt:32768:8:1$uH9N2V8u$d3e...", role=UserRole.ADMIN)
    db.add(admin)
    db.commit()
    db.close()

def seed_chatbot_kb():
    db = SessionLocal()
    db.query(KnowledgeBase).delete()
    
    # Path is now relative to the project root
    kb_path = os.path.join('backend', 'data', 'chatbot_kb.json')
    if not os.path.exists(kb_path):
        # Fallback for manual scripts running from different dirs
        kb_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'chatbot_kb.json')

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
        db.add(kb_entry)
    
    db.commit()
    db.close()

def seed_analytics():
    db = SessionLocal()
    db.query(Visitor).delete()
    
    pages = ["/", "/index.html", "/tours.html", "/destinations.html", "/booking.html", "/about.html"]
    for i in range(100):
        v = Visitor(
            ip_address=f"192.168.1.{random.randint(1, 255)}",
            page_visited=random.choice(pages),
            visit_time=datetime.utcnow() - timedelta(days=random.randint(0, 30))
        )
        db.add(v)
    
    db.commit()
    db.close()

def seed_all():
    print("🌱 Starting database seeding...")
    seed_destinations()
    seed_tours()
    seed_admin()
    seed_chatbot_kb()
    seed_analytics()
    print("✅ Database seeding completed!")

if __name__ == "__main__":
    seed_all()
