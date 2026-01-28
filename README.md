# North Journey Partner (NJP) - Gilgit-Baltistan Tourism Platform

## 🏔️ Overview
A complete tourism management platform for exploring Gilgit-Baltistan, featuring admin controls, tour management, visitor analytics, and an AI chatbot.

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- pip (Python package manager)

### Installation

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Initialize Database**
   ```bash
   python scripts/seed_db.py
   ```
   This creates all tables and seeds initial data (Destinations, Tours, Admin, Chatbot, Analytics).

3. **Run the Server**
   ```bash
   uvicorn backend.main:app --reload
   ```

4. **Access the Platform**
   - **Public Site**: http://127.0.0.1:8000
   - **Admin Panel**: http://127.0.0.1:8000/static/admin/dashboard.html

## 🔐 Admin Credentials
- **Email**: `admin@gbtours.com`
- **Password**: `admin123`

## 📁 Project Structure

```
NJP/
├── backend/
│   ├── data/              # Static data files (chatbot_kb.json)
│   ├── routers/           # API route handlers
│   ├── utils/             # Utility modules (seeding.py)
│   ├── models.py          # Database models
│   ├── schemas.py         # Pydantic schemas
│   ├── database.py        # Database connection
│   ├── auth.py            # JWT & password hashing
│   └── main.py            # FastAPI app entry point
├── static/
│   ├── admin/             # Admin panel pages
│   ├── img/               # Brand & destination images
│   ├── css/               # Stylesheets
│   ├── js/                # JavaScript logic
│   ├── uploads/           # User-uploaded images
│   └── *.html             # Public pages
├── scripts/
│   └── seed_db.py         # Master database seeder
├── database.db            # SQLite database
└── requirements.txt       # Python dependencies
```

## 🛠️ Key Features

### Public Features
- Browse destinations (Hunza, Skardu, Fairy Meadows)
- View tour packages with PKR pricing
- Book tours online
- AI chatbot for assistance
- Photo gallery

### Admin Features
- **Dashboard**: Visitor analytics with 30-day charts
- **Manage Tours**: Create, edit, delete tour packages
- **Manage Destinations**: Full CRUD for destinations
- **View Bookings**: Confirm or cancel bookings
- **Gallery**: Upload and manage images
- **Knowledge Base**: Chatbot Q&A management
- **Maintenance**: Re-seed data via UI

## 💰 Currency
All prices throughout the platform are in **Pakistani Rupees (PKR)**.

## 🔄 Data Management

### Seeding & Resetting Data
To reset or initialize the database with fresh data:
```bash
python scripts/seed_db.py
```
This runs a clean seed of all components. You can also use the **Maintenance** section in the admin panel to seed individual items via the UI.

## 📊 Analytics
The admin dashboard displays:
- Total visitors (last 30 days)
- Total bookings
- Daily visitor trends (bar chart powered by Chart.js)

## 🤖 AI Chatbot
The chatbot uses a keyword-based Knowledge Base system stored in **JSON format**:
- Knowledge base data is maintained in `chatbot_kb.json`
- Run `python seed_chatbot.py` to load/update the chatbot knowledge
- Admins can also add Q&A entries via the **Knowledge Base** section in admin panel
- Supports category-based organization and keyword matching

## 🖼️ Image Management
Uploaded images are stored in `static/uploads/` and served via the `/static/uploads/` route.

## 🔒 Security
- JWT-based authentication
- bcrypt password hashing
- Admin-only routes protected by role checks

## 🌐 Deployment Tips
1. Change `SECRET_KEY` in `backend/auth.py` for production
2. Use a production-grade database (PostgreSQL, MySQL)
3. Set up environment variables for sensitive data
4. Enable HTTPS
5. Configure CORS for your domain

## 📝 License
This project is for educational and commercial use.

## 👨‍💻 Support
For issues or questions, contact the development team or refer to the codebase documentation.

---

**Built with FastAPI, SQLAlchemy, and modern JavaScript**
