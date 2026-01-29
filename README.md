# North Journey Partner (NJP) - Gilgit-Baltistan Tourism Platform

## 🏔️ Overview
A complete tourism management platform for exploring Gilgit-Baltistan, featuring admin controls, tour management, visitor analytics, and an AI chatbot. Now powered by **MongoDB** for high scalability and performance.

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- MongoDB (Local or Atlas)
- pip (Python package manager)

### Installation

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Environment Configuration**
   Create a `.env` file in the root directory (see `.env.example` if available) or set the following environment variables:
   - `MONGO_USER`: Your MongoDB username
   - `MONGO_PASSWORD`: Your MongoDB password
   - `MONGO_CLUSTER`: Your MongoDB cluster URL (e.g., `cluster0.abcde.mongodb.net`)
   - `MONGO_DB`: `njp_db`

3. **Initialize Database**
   ```bash
   python -m backend.utils.reset_db
   ```
   This clears the database and seeds the initial Admin user and Chatbot Knowledge Base.

4. **Run the Server**
   ```bash
   python run.py
   ```

5. **Access the Platform**
   - **Public Site**: http://127.0.0.1:8000
   - **Admin Panel**: http://127.0.0.1:8000/static/admin/login.html

## 🔐 Admin Credentials
- **Email**: `admin@njp.com`
- **Password**: `admin123`

## 📁 Project Structure

```
NJP/
├── backend/
│   ├── data/              # Static data files (chatbot_kb.json)
│   ├── routers/           # API route handlers (FastAPI)
│   ├── utils/             # Utility modules (seeding, reset_db)
│   ├── models.py          # Beanie (MongoDB) models
│   ├── schemas.py         # Pydantic schemas
│   ├── database.py        # MongoDB connection logic
│   ├── auth.py            # JWT & password hashing
│   └── main.py            # FastAPI app entry point
├── static/
│   ├── admin/             # Admin panel pages
│   ├── img/               # Brand & destination images
│   ├── css/               # Stylesheets
│   ├── js/                # JavaScript logic
│   ├── uploads/           # User-uploaded images
│   └── *.html             # Public pages
├── Procfile               # Deployment config for Heroku/Render
├── vercel.json            # Deployment config for Vercel
├── runtime.txt            # Python runtime version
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
- **Dashboard**: Real-time visitor analytics and booking stats
- **Manage Tours**: Create, edit, delete tour packages
- **Manage Destinations**: Full CRUD for destinations
- **View Bookings**: Confirm or cancel bookings
- **Gallery**: Upload and manage images
- **Knowledge Base**: Chatbot Q&A management
- **Maintenance**: Seed or reset data via UI

## 💰 Currency
All prices throughout the platform are in **Pakistani Rupees (PKR)**.

## 🤖 AI Chatbot
The chatbot uses a keyword-based Knowledge Base system stored in MongoDB:
- Initial data is loaded from `backend/data/chatbot_kb.json`.
- Admins can manage Q&A entries via the **Knowledge Base** section in the admin panel.
- Supports category-based organization and keyword matching.

## 🔒 Security
- JWT-based authentication
- bcrypt password hashing
- Admin-only routes protected by role-based access control (RBAC)

## 🌐 Deployment
The project is deployment-ready for:
- **Vercel**: Uses `vercel.json`.
- **Render/Heroku**: Uses `Procfile` and `runtime.txt`.

**Important**: Ensure all environment variables are set in your deployment platform's dashboard.

## 📝 License
This project is for educational and commercial use.

---

**Built with FastAPI, MongoDB (Beanie), and modern JavaScript**
