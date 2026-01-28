from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from backend.database import engine, Base, SessionLocal
from backend.models import Visitor
from backend.routers import public, auth, admin, booking, chatbot
import os

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="North Journey Partner",
    description="Backend for North Journey Partner",
    version="1.0.0"
)

# Visitor Tracking Middleware
@app.middleware("http")
async def log_visitor(request: Request, call_next):
    # Only log page views, not static files or internal APIs if preferred, 
    # but for simplicity let's log all hits to the root or specific pages
    path = request.url.path
    if not path.startswith("/static") and not path.startswith("/api"):
        db = SessionLocal()
        try:
            visitor = Visitor(
                ip_address=request.client.host,
                page_visited=path
            )
            db.add(visitor)
            db.commit()
        except:
            pass # Don't block request on logging error
        finally:
            db.close()
            
    response = await call_next(request)
    return response

# Mount static files
os.makedirs("static", exist_ok=True)
# We mount all static files to /static to allow referencing css/js
app.mount("/static", StaticFiles(directory="static"), name="static")

# Include Routers
app.include_router(public.router)
app.include_router(auth.router)
app.include_router(admin.router)
app.include_router(booking.router)
app.include_router(chatbot.router)

# Serve the Single Page Application or Static Pages
# We will catch all non-api routes and return index.html for SPA if we were doing SPA, 
# but here we have specific HTML files. 
# Let's map the root to index.html

@app.get("/")
async def read_root():
    return FileResponse('static/index.html')

@app.get("/{page}")
async def read_page(page: str):
    # Security: Ensure page is safe and exists
    if page in ["index.html", "about.html", "destinations.html", "tours.html", "booking.html", "contact.html", "gallery.html"]:
        return FileResponse(f'static/{page}')
    return FileResponse('static/index.html') # Default or 404
