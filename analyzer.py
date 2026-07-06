# models/analyzer.py - AI-based burnout, productivity, and eco scoring

import numpy as np
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.preprocessing import MinMaxScaler
import pickle, os

MODEL_PATH = os.path.join(os.path.dirname(__file__), 'burnout_model.pkl')
SCALER_PATH = os.path.join(os.path.dirname(__file__), 'scaler.pkl')

# ---------------------------------------------------------------------------
# Burnout Risk Model (train once on synthetic data, reuse afterwards)
# ---------------------------------------------------------------------------

def _generate_training_data():
    """Generate synthetic training data for burnout classification."""
    np.random.seed(42)
    n = 500
    study   = np.random.uniform(2, 14, n)
    sleep   = np.random.uniform(3, 10, n)
    exercise= np.random.uniform(0, 120, n)
    screen  = np.random.uniform(1, 12, n)
    stress  = np.random.uniform(1, 10, n)
    mood    = np.random.uniform(1, 10, n)

    # Burnout heuristic: high study+screen+stress, low sleep+exercise+mood
    score = (study * 0.25 + screen * 0.2 + stress * 0.3
             - sleep * 0.3 - (exercise / 60) * 0.2 - mood * 0.15)
    labels = (score > score.mean()).astype(int)

    X = np.column_stack([study, sleep, exercise, screen, stress, mood])
    return X, labels


def get_model_and_scaler():
    if os.path.exists(MODEL_PATH) and os.path.exists(SCALER_PATH):
        with open(MODEL_PATH, 'rb') as f:
            model = pickle.load(f)
        with open(SCALER_PATH, 'rb') as f:
            scaler = pickle.load(f)
        return model, scaler

    X, y = _generate_training_data()
    scaler = MinMaxScaler()
    X_scaled = scaler.fit_transform(X)
    model = GradientBoostingClassifier(n_estimators=100, random_state=42)
    model.fit(X_scaled, y)

    with open(MODEL_PATH, 'wb') as f:
        pickle.dump(model, f)
    with open(SCALER_PATH, 'wb') as f:
        pickle.dump(scaler, f)
    return model, scaler


# ---------------------------------------------------------------------------
# Public scoring functions
# ---------------------------------------------------------------------------

def calculate_burnout_risk(study, sleep, exercise, screen, stress, mood):
    """Return burnout probability (0-100)."""
    model, scaler = get_model_and_scaler()
    X = np.array([[study, sleep, exercise, screen, stress, mood]])
    X_scaled = scaler.transform(X)
    prob = model.predict_proba(X_scaled)[0][1]
    return round(prob * 100, 1)


def calculate_productivity_score(study, sleep, exercise, screen, stress, mood):
    """Weighted formula → 0-100 score."""
    score = (
        min(study, 10) / 10 * 30 +
        min(sleep, 9) / 9 * 25 +
        min(exercise, 60) / 60 * 20 +
        max(0, (12 - screen)) / 12 * 15 +
        (11 - stress) / 10 * 5 +
        mood / 10 * 5
    )
    return round(min(score, 100), 1)


def calculate_eco_score(electricity_kwh, water_litres, plastic_items):
    """Lower usage → higher eco score (0-100)."""
    elec_score  = max(0, 100 - electricity_kwh * 10)
    water_score = max(0, 100 - water_litres * 0.05)
    plastic_score = max(0, 100 - plastic_items * 5)
    return round((elec_score * 0.4 + water_score * 0.35 + plastic_score * 0.25), 1)


def calculate_lifestyle_balance(study, sleep, exercise, screen):
    """Balance score based on WHO-recommended ranges."""
    sleep_ok    = 1 if 7 <= sleep <= 9 else 0
    study_ok    = 1 if 4 <= study <= 8 else 0
    exercise_ok = 1 if exercise >= 30 else 0
    screen_ok   = 1 if screen <= 6 else 0
    return round((sleep_ok + study_ok + exercise_ok + screen_ok) / 4 * 100, 1)


# ---------------------------------------------------------------------------
# Recommendation Engine
# ---------------------------------------------------------------------------

def generate_recommendations(entry_data: dict) -> list:
    recs = []
    sleep   = entry_data.get('sleep_hours', 0)
    study   = entry_data.get('study_hours', 0)
    exercise= entry_data.get('exercise_minutes', 0)
    screen  = entry_data.get('screen_time', 0)
    stress  = entry_data.get('stress_level', 5)
    mood    = entry_data.get('mood', 5)
    water   = entry_data.get('water_intake', 0)
    burnout = entry_data.get('burnout_risk', 0)

    if sleep < 7:
        recs.append({'icon': '😴', 'category': 'Sleep', 'text': f'You slept {sleep}h. Aim for 7-9 hours to reduce burnout risk.'})
    if sleep > 9:
        recs.append({'icon': '⏰', 'category': 'Sleep', 'text': 'Oversleeping can cause fatigue. Try to cap sleep at 9 hours.'})
    if exercise < 30:
        recs.append({'icon': '🏃', 'category': 'Exercise', 'text': f'Only {exercise} min of exercise. WHO recommends ≥30 min/day.'})
    if screen > 6:
        recs.append({'icon': '📵', 'category': 'Screen Time', 'text': f'{screen}h screen time is high. Try the 20-20-20 rule.'})
    if study > 10:
        recs.append({'icon': '📚', 'category': 'Study', 'text': 'Studying >10h can be counterproductive. Take regular breaks.'})
    if stress >= 7:
        recs.append({'icon': '🧘', 'category': 'Stress', 'text': f'Stress level {stress}/10. Try meditation or deep breathing.'})
    if mood <= 4:
        recs.append({'icon': '😊', 'category': 'Mood', 'text': 'Low mood detected. Consider social activities or a short walk.'})
    if water < 2:
        recs.append({'icon': '💧', 'category': 'Hydration', 'text': f'Only {water}L water. Drink at least 2-3 litres daily.'})
    if burnout >= 70:
        recs.append({'icon': '🚨', 'category': 'Burnout Alert', 'text': 'High burnout risk! Take a rest day and talk to someone.'})

    if not recs:
        recs.append({'icon': '🌟', 'category': 'Great Job', 'text': 'Your habits look balanced today. Keep it up!'})
    return recs


def generate_eco_recommendations(eco_data: dict) -> list:
    recs = []
    elec    = eco_data.get('electricity_kwh', 0)
    water   = eco_data.get('water_litres', 0)
    plastic = eco_data.get('plastic_items', 0)

    if elec > 5:
        recs.append({'icon': '⚡', 'text': 'Switch off unused devices and use energy-efficient bulbs.'})
    if water > 150:
        recs.append({'icon': '🚿', 'text': 'Reduce shower time and fix leaky taps to save water.'})
    if plastic > 3:
        recs.append({'icon': '♻️', 'text': 'Switch to reusable bags and bottles to cut plastic waste.'})
    if not recs:
        recs.append({'icon': '🌱', 'text': 'Great eco habits! Your carbon footprint is low today.'})
    return recs
