# AI-Powered Retail Location Intelligence Platform

## 📋 Project Overview

A Django-based web application that helps entrepreneurs find optimal locations for their retail businesses using AI-driven insights, heatmap visualization, and growth analysis.

---

## 🏗️ Technical Stack

| Component | Technology |
|-----------|------------|
| Backend | Django 4.2+ |
| API | Django REST Framework |
| Database | SQLite (db.sqlite3) |
| Server | Gunicorn |
| Maps | Leaflet.js with CARTO dark tiles |
| Frontend | HTML5, CSS3, JavaScript |

---

## 📁 Project Structure

```
techpanthers/
├── core/                  # Core models and data
│   ├── models.py         # City, Area, StoreLocation models
│   └── management/      # Data loading command
├── api/                 # API endpoints
│   ├── views.py         # Heatmap, Area, Location endpoints
│   └── urls.py         # API routes
├── recommendations/       # Growth & Profitability
│   ├── views.py        # TopGrowth, Profitability, BusinessStrategy
│   └── urls.py
├── chatbot/             # AI Assistant
│   └── views.py        # Rule-based chatbot
├── templates/           # Frontend UI
│   └── base.html      # Main template with all features
├── location_intel/     # Django settings
├── data.json           # Location data (Pune, Mumbai, Delhi, Bangalore)
├── requirements.txt   # Dependencies
├── Procfile            # Deployment config
└── manage.py          # Django management
```

---

## 🔌 API Endpoints

| Endpoint | Purpose |
|----------|----------|
| /api/heatmap/ | Heatmap data with stats |
| /api/growth/ | Top 3 growing opportunities |
| /api/profitability/ | Profit calculator |
| /api/chatbot/chat/ | AI assistant |

---

## 🎯 Features

### 1. Heatmap Analysis
- Interactive map with colored circles
- Stats: Total areas, avg foot traffic, daily orders, top area
- City filter (Pune, Mumbai, Delhi, Bangalore)

### 2. Top Growing Opportunities
- Growth score calculation
- Competition level (Low/Medium/High)
- Recommended business types

### 3. Detailed Analysis
- Profit estimation
- Risk analysis
- Customer segments
- Pricing strategies

### 4. AI Chatbot
- Location queries
- Growth analysis
- Profit estimation

---

## 🚀 Deployment

### Local Run:
```bash
pip install -r requirements.txt
python manage.py runserver
```

### Production (PythonAnywhere):
```bash
gunicorn location_intel.wsgi --bind 0.0.0.0:$PORT
```

### GitHub Push:
```bash
git add .
git commit -m "Django location intelligence project"
git remote set-url origin https://github.com/username/repo.git
git push -u origin main
```

---

## 📊 Key Files

- settings.py: Django configuration
- urls.py: URL routing
- models.py: Database models
- views.py: Business logic
- base.html: Frontend UI

---

## ✅ Requirements

- Django>=4.2
- djangorestframework>=3.14
- pandas>=2.0
- gunicorn>=21.0

---

## 📱 Use Cases

1. **Finding Best Location**: Enter budget and preferences → Get recommended areas
2. **Competitor Analysis**: View existing stores in an area
3. **Profit Estimation**: Calculate expected monthly profit
4. **Growth Prediction**: Identify emerging business opportunities
5. **AI Assistant**: Ask natural language questions about locations

---

## 🏆 Key Features Summary

- Heatmap visualization with demand scoring
- Top 3 growing business opportunities
- Profitability calculator
- Risk analysis
- AI-powered chatbot assistant
- City-based filtering
- Saved searches (localStorage)

---

## Technical Report by Pranjal Jatkar