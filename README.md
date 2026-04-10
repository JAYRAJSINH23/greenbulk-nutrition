# 🌿 GreenBulk Nutrition — Elite Supplement Science

A high-fidelity, high-performance e-commerce platform for fitness supplements.

## 🚀 Key Features

### 🔐 Security & Reliability
- **Password Hashing**: Industry-standard `bcrypt` hashing with salt rounds.
- **JWT Authentication**: Secure stateless auth with short-lived access tokens and long-lived refresh tokens.
...
- **Rate Limiting**: Integrated `Flask-Limiter` to prevent brute-force attacks on sensitive routes.
- **Input Validation**: Strict schema-based validation using `Marshmallow` for all `POST/PUT` operations.

### 🗄️ Database & Performance
- **Production Ready**: Optimized for **MySQL** and **PostgreSQL** with indexed Foreign Keys.
- **Pagination**: High-performance paginated item fetching (12 items per page).
- **Caching**: Centralized caching layer using `Flask-Caching` (extendable to Redis).
- **Service Layer**: Clean architecture with business logic decoupled from API routing.

### 💳 Payment & Features
- **Razorpay Integration**: Native support for Razorpay with secure signature verification.
- **E-Commerce Essentials**: Built-in models for Products, Variants, Categories, Orders, and Reviews.
- **Analytics**: Admin dashboard stats ready for reporting.

---

## 🛠️ Setup Instructions

### 1. Prerequisites
- Python 3.10+
- MySQL or PostgreSQL (Optional, defaults to SQLite)

### 2. Installation
```bash
# Clone the repository
git clone <repo-url>
cd greenbulk-nutrition

# Set up virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Environment Configuration
Copy `.env.example` to `.env` in the `backend/` directory:
```bash
cp backend/.env.example backend/.env
```
Fill in your `SECRET_KEY`, `DATABASE_URL`, and `RAZORPAY` keys.

### 4. Database Seeding
Initialize the database with sample premium products:
```bash
cd backend
python seed.py
```

### 5. Running the Application
```bash
# Start backend (Port 5000)
python app.py

# Open frontend
# Open frontend/index.html in your browser or use Live Server
```

---

## 🧪 Testing
Run the automated test suite to ensure stability:
```bash
pytest
```

## 📊 API Documentation
The API follows standard REST principles and returns JSON responses. Key blueprints:
- `/api/auth`: Login, Register, Refresh Token
- `/api/products`: Listing (Paginated), Details, Admin CRUD
- `/api/orders`: Create, History, Dashboard Stats
- `/api/payment`: Create Razorpay Order, Verify Signature

---

## 🌟 Visuals
The platform features a stunning **Glassmorphism UI** optimized for conversion and performance.
![Hero Section Mockup](fitness_hero_banner.png)

---
*Created by Antigravity - Advanced Coding Agent*
