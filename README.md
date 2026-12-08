# EcoThreads – Smart Textile Waste Management System

A full-stack, AI-powered web platform designed to eliminate landfill textile waste by connecting **Households**, **Garment/Textile Manufacturers**, **Recyclers**, **Upcycling Units**, and **NGOs**.

---

## 🌟 Key Features & AI Innovation

1. **AI Recycler Matching Engine**:
   - Multi-criteria recommendation algorithm evaluating material compatibility, distance proximity (km), and operational capacity.
   - Calculates a **Match Score (0–98%)** and provides human-readable explanation breakdowns for top recommended recyclers.

2. **Smart Pickup Priority Prediction**:
   - Data-driven predictive engine analyzing location density, pending pickup counts, and historical collection patterns.
   - Assigns **`HIGH`**, **`MEDIUM`**, or **`LOW`** priority ratings with regional route recommendations for administrators.

3. **AI Waste Analytics**:
   - Interactive **Chart.js** charts (Monthly Trends, Category Breakdown, Circular Processing Doughnut Split, Location-wise Distribution).
   - Automated natural language insights summarizing environmental patterns.

4. **Circular Economy Outcomes**:
   - Tracks final processing decisions made by recyclers/NGOs: **Reuse** (NGO donation), **Repair** (Upcycling unit), or **Recycle** (Fiber spinning).

5. **Rewards & Gamification**:
   - Award points (**+10 for waste submission**, **+20 for completed pickup**) with eco-badge progression tiers.

6. **Live GIS Map & CSV Export**:
   - Leaflet.js + OpenStreetMap view displaying waste locations and recycler facilities.
   - One-click CSV export for database reporting.

---

## 👥 User Roles & Test Credentials

| Role | Access Path | Credentials | Description |
| :--- | :--- | :--- | :--- |
| **User (Household)** | `/login` | `dharanya@example.com` / `user123` | Submit textile waste batches, track pickup stepper, earn rewards. |
| **User (Garment Co)** | `/login` | `contact@apexgarments.com` / `company123` | Industrial textile batch submissions and impact metrics. |
| **Recycler Partner** | `/login` | `info@abcdenimrecycling.com` / `recycler123` | View matched waste, accept requests, schedule pickup date, set processing outcome. |
| **Clothing NGO** | `/login` | `help@clothingaid.org` / `ngo123` | View reusable clothes donations and manage logistics. |
| **Admin** | `/admin-login` | `admin@ecothreads.org` / `admin123` | Full administrative control, approve recyclers, AI analytics, GIS map, CSV export. |

---

## 🚀 Quick Setup & Installation Guide

### Prerequisites
- Python 3.10+ installed
- MongoDB installed and running on default port `mongodb://localhost:27017/`

### 1. Clone / Navigate to Directory
```bash
cd e:\ecothreads
```

### 2. Install Dependencies
```bash
python -m pip install -r requirements.txt
```

### 3. Seed MongoDB Database with Demo Data
Run the seeder script to populate initial sample users, recyclers, waste submissions, notifications, and analytics:
```bash
python seed_data.py
```

### 4. Run the Flask Web Application
```bash
python app.py
```

Open your browser and navigate to: **`http://127.0.0.1:5000`**

---

## 📁 Project Architecture

```
ecothreads/
│
├── app.py                      # Main Flask application entry point
├── config.py                   # Configuration and secret keys
├── requirements.txt            # Python dependencies
├── seed_data.py                # Database initial seeder script
├── README.md                   # System documentation
│
├── models/
│   ├── db.py                   # MongoDB connector
│   ├── user.py                 # User & authentication model
│   ├── waste.py                # Waste submission & status model
│   ├── recycler.py             # Recycler organization model
│   ├── pickup.py                # Pickup request & scheduling model
│   └── notification.py         # Notification alert model
│
├── ai/
│   ├── recycler_matching.py    # AI Multi-criteria Recycler Matcher
│   ├── pickup_prediction.py   # AI Smart Pickup Priority Predictor
│   └── analytics.py            # AI Analytics & Natural Language Generator
│
├── routes/
│   ├── auth.py                 # Login, Registration & Auth routes
│   ├── user.py                 # Household & Garment Company user portal
│   ├── recycler.py             # Recycler & NGO portal
│   ├── admin.py                # System Admin management & AI dashboards
│   └── api.py                  # JSON REST API for maps and charts
│
├── templates/
│   ├── base.html               # Base layout template with sidebar/navbar
│   ├── index.html              # Modern Sustainability Landing Page
│   ├── auth/                   # Registration and login templates
│   ├── user/                   # User dashboard, waste form, rewards, impact
│   ├── recycler/               # Recycler marketplace and pickup scheduler
│   └── admin/                  # Admin dashboard, users, analytics, predictions, GIS map, CSV
│
├── static/
│   ├── css/style.css           # EcoThreads Design System (Forest/Sage Green)
│   └── js/main.js              # Chart.js, Leaflet map & interactive UI scripts
│
└── uploads/                    # Optional batch photo uploads
```
