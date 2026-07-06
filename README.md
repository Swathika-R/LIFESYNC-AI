# LifeSync AI – Student Wellness & Impact Analyzer

An AI-powered student wellness tracking system that monitors lifestyle habits,
calculates burnout risk, and provides personalized recommendations with an
interactive dashboard.

---

## Features

| Feature | Description |
|---|---|
| Auth | Register / Login / Logout with bcrypt password hashing |
| Dashboard | Burnout %, Productivity Score, Lifestyle Balance, charts |
| Daily Logging | Study, sleep, exercise, screen time, stress, mood, water |
| AI Analysis | ML-based burnout risk + weighted productivity score |
| Eco Tracker | Electricity, water, plastic usage with eco score |
| Recommendations | Personalized wellness & eco tips |
| Reports | Download weekly data as PDF or CSV |
| Dark Mode | Toggle via top navbar |
| Text-to-Speech | Read recommendations aloud |

---

## Tech Stack

- **Backend**: Python 3.10+, Flask, Flask-Login, Flask-SQLAlchemy
- **Database**: SQLite (file: `instance/lifesync.db`)
- **AI/ML**: scikit-learn (Gradient Boosting Classifier)
- **Data**: pandas, numpy
- **Visualization**: matplotlib, seaborn
- **Reports**: reportlab (PDF), csv (built-in)
- **Frontend**: Bootstrap 5, Font Awesome, vanilla JS

---

## Project Structure

```
life_sync_ai/
├── app.py                  # Main Flask app & all routes
├── requirements.txt
├── sample_data.csv         # Sample dataset for reference
├── README.md
├── database/
│   ├── __init__.py
│   └── models.py           # SQLAlchemy models (User, DailyEntry, EcoEntry)
├── models/
│   ├── __init__.py
│   └── analyzer.py         # ML scoring & recommendation engine
├── utils/
│   ├── __init__.py
│   └── helpers.py          # Chart generation & PDF/CSV export
├── templates/
│   ├── base.html           # Sidebar layout
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── entry_form.html     # Add / Edit daily entry
│   ├── entries.html        # Entry list with CRUD
│   ├── eco.html            # Eco tracker
│   └── reports.html        # Weekly report view + download
└── static/
    ├── css/style.css
    └── js/app.js
```

---

## Setup & Run

### 1. Clone / navigate to project

```bash
cd life_sync_ai
```

### 2. Create virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the app

```bash
python app.py
```

The app starts at **http://127.0.0.1:5000**

### 5. Demo account

A demo account is auto-created with 7 days of sample data:

| Field | Value |
|---|---|
| Email | demo@lifesync.ai |
| Password | demo1234 |

---

## Environment Variables (optional)

| Variable | Default | Description |
|---|---|---|
| `SECRET_KEY` | `lifesync-secret-2024` | Flask session secret |

Set via `.env` or shell export before running.

---

## Scoring Formulas

### Burnout Risk (ML)
Gradient Boosting Classifier trained on synthetic data using:
`study_hours, sleep_hours, exercise_minutes, screen_time, stress_level, mood`
→ Returns probability 0–100%

### Productivity Score (Weighted)
```
score = study(30%) + sleep(25%) + exercise(20%) + screen_inverse(15%) + stress_inverse(5%) + mood(5%)
```

### Eco Score
```
eco = electricity_score(40%) + water_score(35%) + plastic_score(25%)
```
Higher score = lower environmental impact.

### Lifestyle Balance
Based on WHO-recommended ranges:
- Sleep: 7–9h ✓
- Study: 4–8h ✓
- Exercise: ≥30 min ✓
- Screen: ≤6h ✓

---

## Screenshots

| Page | Description |
|---|---|
| `/login` | Auth page with demo hint |
| `/dashboard` | Score cards, charts, recommendations |
| `/entry/add` | Daily habit logging form |
| `/entries` | Full entry history with edit/delete |
| `/eco` | Eco impact tracker |
| `/reports` | Weekly summary + PDF/CSV download |
