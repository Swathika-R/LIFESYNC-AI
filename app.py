# app.py – LifeSync AI: Student Wellness & Impact Analyzer
# Run: python app.py

import os
from datetime import datetime, timedelta, date
from flask import (Flask, render_template, request, redirect, url_for,
                   flash, session, jsonify, send_file, make_response)
from flask_login import (LoginManager, login_user, logout_user,
                         login_required, current_user)
import bcrypt
import io

from database.models import db, User, DailyEntry, EcoEntry
from models.analyzer import (calculate_burnout_risk, calculate_productivity_score,
                              calculate_eco_score, calculate_lifestyle_balance,
                              generate_recommendations, generate_eco_recommendations)
from utils.helpers import (generate_trend_chart, generate_weekly_bar_chart,
                           generate_heatmap, generate_burnout_gauge,
                           generate_csv_report, generate_pdf_report)

# ---------------------------------------------------------------------------
# App configuration
# ---------------------------------------------------------------------------
app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'lifesync-secret-2024')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///lifesync.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message_category = 'info'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# ---------------------------------------------------------------------------
# Auth routes
# ---------------------------------------------------------------------------

@app.route('/')
def index():
    return redirect(url_for('dashboard') if current_user.is_authenticated else url_for('login'))


@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        name     = request.form['name'].strip()
        email    = request.form['email'].strip().lower()
        password = request.form['password']
        if User.query.filter_by(email=email).first():
            flash('Email already registered.', 'danger')
            return redirect(url_for('register'))
        hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
        user = User(name=name, email=email, password_hash=hashed)
        db.session.add(user)
        db.session.commit()
        flash('Account created! Please log in.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        email    = request.form['email'].strip().lower()
        password = request.form['password']
        user = User.query.filter_by(email=email).first()
        if user and bcrypt.checkpw(password.encode(), user.password_hash.encode()):
            login_user(user, remember=True)
            return redirect(url_for('dashboard'))
        flash('Invalid email or password.', 'danger')
    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out successfully.', 'info')
    return redirect(url_for('login'))


# ---------------------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------------------

@app.route('/dashboard')
@login_required
def dashboard():
    today   = date.today()
    week_ago = today - timedelta(days=6)

    entries     = (DailyEntry.query
                   .filter_by(user_id=current_user.id)
                   .filter(DailyEntry.date >= week_ago)
                   .order_by(DailyEntry.date).all())
    eco_entries = (EcoEntry.query
                   .filter_by(user_id=current_user.id)
                   .filter(EcoEntry.date >= week_ago)
                   .order_by(EcoEntry.date).all())

    latest = entries[-1] if entries else None
    recs   = generate_recommendations(latest.__dict__ if latest else {})
    eco_recs = generate_eco_recommendations(eco_entries[-1].__dict__ if eco_entries else {})

    trend_chart   = generate_trend_chart(entries)
    bar_chart     = generate_weekly_bar_chart(entries)
    heatmap_chart = generate_heatmap(entries)
    gauge_chart   = generate_burnout_gauge(latest.burnout_risk if latest else 0)

    # Weekly averages
    avg = {}
    if entries:
        avg['study']    = round(sum(e.study_hours for e in entries) / len(entries), 1)
        avg['sleep']    = round(sum(e.sleep_hours for e in entries) / len(entries), 1)
        avg['exercise'] = round(sum(e.exercise_minutes for e in entries) / len(entries), 1)
        avg['screen']   = round(sum(e.screen_time for e in entries) / len(entries), 1)
        avg['burnout']  = round(sum(e.burnout_risk for e in entries) / len(entries), 1)
        avg['productivity'] = round(sum(e.productivity_score for e in entries) / len(entries), 1)
        avg['balance']  = calculate_lifestyle_balance(avg['study'], avg['sleep'],
                                                      avg['exercise'], avg['screen'])
    return render_template('dashboard.html',
                           latest=latest, avg=avg, entries=entries,
                           eco_entries=eco_entries, recs=recs, eco_recs=eco_recs,
                           trend_chart=trend_chart, bar_chart=bar_chart,
                           heatmap_chart=heatmap_chart, gauge_chart=gauge_chart)


# ---------------------------------------------------------------------------
# Daily Entry CRUD
# ---------------------------------------------------------------------------

@app.route('/entry/add', methods=['GET', 'POST'])
@login_required
def add_entry():
    if request.method == 'POST':
        study    = float(request.form.get('study_hours', 0))
        sleep    = float(request.form.get('sleep_hours', 0))
        exercise = float(request.form.get('exercise_minutes', 0))
        screen   = float(request.form.get('screen_time', 0))
        stress   = int(request.form.get('stress_level', 5))
        mood     = int(request.form.get('mood', 5))
        water    = float(request.form.get('water_intake', 0))
        entry_date = datetime.strptime(request.form.get('date', str(date.today())), '%Y-%m-%d').date()

        burnout      = calculate_burnout_risk(study, sleep, exercise, screen, stress, mood)
        productivity = calculate_productivity_score(study, sleep, exercise, screen, stress, mood)

        # Prevent duplicate entry for same date
        existing = DailyEntry.query.filter_by(user_id=current_user.id, date=entry_date).first()
        if existing:
            flash('Entry for this date already exists. Edit it instead.', 'warning')
            return redirect(url_for('entries'))

        entry = DailyEntry(user_id=current_user.id, date=entry_date,
                           study_hours=study, sleep_hours=sleep,
                           exercise_minutes=exercise, screen_time=screen,
                           stress_level=stress, mood=mood, water_intake=water,
                           burnout_risk=burnout, productivity_score=productivity)
        db.session.add(entry)
        db.session.commit()
        flash('Entry saved!', 'success')
        return redirect(url_for('dashboard'))
    return render_template('entry_form.html', entry=None, today=str(date.today()))


@app.route('/entry/edit/<int:entry_id>', methods=['GET', 'POST'])
@login_required
def edit_entry(entry_id):
    entry = DailyEntry.query.filter_by(id=entry_id, user_id=current_user.id).first_or_404()
    if request.method == 'POST':
        entry.study_hours      = float(request.form.get('study_hours', 0))
        entry.sleep_hours      = float(request.form.get('sleep_hours', 0))
        entry.exercise_minutes = float(request.form.get('exercise_minutes', 0))
        entry.screen_time      = float(request.form.get('screen_time', 0))
        entry.stress_level     = int(request.form.get('stress_level', 5))
        entry.mood             = int(request.form.get('mood', 5))
        entry.water_intake     = float(request.form.get('water_intake', 0))
        entry.burnout_risk     = calculate_burnout_risk(
            entry.study_hours, entry.sleep_hours, entry.exercise_minutes,
            entry.screen_time, entry.stress_level, entry.mood)
        entry.productivity_score = calculate_productivity_score(
            entry.study_hours, entry.sleep_hours, entry.exercise_minutes,
            entry.screen_time, entry.stress_level, entry.mood)
        db.session.commit()
        flash('Entry updated!', 'success')
        return redirect(url_for('entries'))
    return render_template('entry_form.html', entry=entry, today=str(entry.date))


@app.route('/entry/delete/<int:entry_id>', methods=['POST'])
@login_required
def delete_entry(entry_id):
    entry = DailyEntry.query.filter_by(id=entry_id, user_id=current_user.id).first_or_404()
    db.session.delete(entry)
    db.session.commit()
    flash('Entry deleted.', 'info')
    return redirect(url_for('entries'))


@app.route('/entries')
@login_required
def entries():
    all_entries = (DailyEntry.query.filter_by(user_id=current_user.id)
                   .order_by(DailyEntry.date.desc()).all())
    return render_template('entries.html', entries=all_entries)


# ---------------------------------------------------------------------------
# Eco Tracker
# ---------------------------------------------------------------------------

@app.route('/eco', methods=['GET', 'POST'])
@login_required
def eco_tracker():
    if request.method == 'POST':
        electricity = float(request.form.get('electricity_kwh', 0))
        water       = float(request.form.get('water_litres', 0))
        plastic     = int(request.form.get('plastic_items', 0))
        entry_date  = datetime.strptime(request.form.get('date', str(date.today())), '%Y-%m-%d').date()
        eco_score   = calculate_eco_score(electricity, water, plastic)

        existing = EcoEntry.query.filter_by(user_id=current_user.id, date=entry_date).first()
        if existing:
            flash('Eco entry for this date already exists.', 'warning')
        else:
            eco = EcoEntry(user_id=current_user.id, date=entry_date,
                           electricity_kwh=electricity, water_litres=water,
                           plastic_items=plastic, eco_score=eco_score)
            db.session.add(eco)
            db.session.commit()
            flash(f'Eco entry saved! Eco Score: {eco_score}', 'success')
        return redirect(url_for('eco_tracker'))

    eco_entries = (EcoEntry.query.filter_by(user_id=current_user.id)
                   .order_by(EcoEntry.date.desc()).limit(14).all())
    latest_eco  = eco_entries[0] if eco_entries else None
    eco_recs    = generate_eco_recommendations(latest_eco.__dict__ if latest_eco else {})
    return render_template('eco.html', eco_entries=eco_entries,
                           eco_recs=eco_recs, today=str(date.today()))


@app.route('/eco/delete/<int:eco_id>', methods=['POST'])
@login_required
def delete_eco(eco_id):
    eco = EcoEntry.query.filter_by(id=eco_id, user_id=current_user.id).first_or_404()
    db.session.delete(eco)
    db.session.commit()
    flash('Eco entry deleted.', 'info')
    return redirect(url_for('eco_tracker'))


# ---------------------------------------------------------------------------
# Reports
# ---------------------------------------------------------------------------

@app.route('/reports')
@login_required
def reports():
    week_ago = date.today() - timedelta(days=6)
    entries     = (DailyEntry.query.filter_by(user_id=current_user.id)
                   .filter(DailyEntry.date >= week_ago).order_by(DailyEntry.date).all())
    eco_entries = (EcoEntry.query.filter_by(user_id=current_user.id)
                   .filter(EcoEntry.date >= week_ago).order_by(EcoEntry.date).all())
    return render_template('reports.html', entries=entries, eco_entries=eco_entries)


@app.route('/reports/download/csv')
@login_required
def download_csv():
    week_ago = date.today() - timedelta(days=6)
    entries     = (DailyEntry.query.filter_by(user_id=current_user.id)
                   .filter(DailyEntry.date >= week_ago).order_by(DailyEntry.date).all())
    eco_entries = (EcoEntry.query.filter_by(user_id=current_user.id)
                   .filter(EcoEntry.date >= week_ago).order_by(EcoEntry.date).all())
    csv_data = generate_csv_report(entries, eco_entries)
    response = make_response(csv_data)
    response.headers['Content-Disposition'] = 'attachment; filename=lifesync_report.csv'
    response.headers['Content-Type'] = 'text/csv'
    return response


@app.route('/reports/download/pdf')
@login_required
def download_pdf():
    week_ago = date.today() - timedelta(days=6)
    entries     = (DailyEntry.query.filter_by(user_id=current_user.id)
                   .filter(DailyEntry.date >= week_ago).order_by(DailyEntry.date).all())
    eco_entries = (EcoEntry.query.filter_by(user_id=current_user.id)
                   .filter(EcoEntry.date >= week_ago).order_by(EcoEntry.date).all())
    pdf_buf = generate_pdf_report(current_user, entries, eco_entries)
    return send_file(pdf_buf, mimetype='application/pdf',
                     as_attachment=True, download_name='lifesync_report.pdf')


# ---------------------------------------------------------------------------
# API endpoint for live chart data (AJAX)
# ---------------------------------------------------------------------------

@app.route('/api/chart-data')
@login_required
def chart_data():
    week_ago = date.today() - timedelta(days=6)
    entries  = (DailyEntry.query.filter_by(user_id=current_user.id)
                .filter(DailyEntry.date >= week_ago).order_by(DailyEntry.date).all())
    return jsonify({
        'labels':      [e.date.strftime('%m/%d') for e in entries],
        'study':       [e.study_hours for e in entries],
        'sleep':       [e.sleep_hours for e in entries],
        'screen':      [e.screen_time for e in entries],
        'burnout':     [e.burnout_risk for e in entries],
        'productivity':[e.productivity_score for e in entries],
    })


# ---------------------------------------------------------------------------
# Seed sample data (dev helper)
# ---------------------------------------------------------------------------

def seed_sample_data(user_id):
    """Insert 7 days of sample data for a new user."""
    import random
    random.seed(user_id)
    for i in range(7):
        d = date.today() - timedelta(days=6 - i)
        if DailyEntry.query.filter_by(user_id=user_id, date=d).first():
            continue
        study    = round(random.uniform(3, 10), 1)
        sleep    = round(random.uniform(5, 9), 1)
        exercise = round(random.uniform(0, 90), 0)
        screen   = round(random.uniform(2, 10), 1)
        stress   = random.randint(3, 9)
        mood     = random.randint(3, 9)
        water    = round(random.uniform(1, 3), 1)
        burnout  = calculate_burnout_risk(study, sleep, exercise, screen, stress, mood)
        prod     = calculate_productivity_score(study, sleep, exercise, screen, stress, mood)
        db.session.add(DailyEntry(user_id=user_id, date=d, study_hours=study,
                                  sleep_hours=sleep, exercise_minutes=exercise,
                                  screen_time=screen, stress_level=stress, mood=mood,
                                  water_intake=water, burnout_risk=burnout,
                                  productivity_score=prod))
        eco_score = calculate_eco_score(
            round(random.uniform(1, 8), 1),
            round(random.uniform(50, 250), 0),
            random.randint(0, 6))
        db.session.add(EcoEntry(user_id=user_id, date=d,
                                electricity_kwh=round(random.uniform(1, 8), 1),
                                water_litres=round(random.uniform(50, 250), 0),
                                plastic_items=random.randint(0, 6),
                                eco_score=eco_score))
    db.session.commit()


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        # Create demo account if not exists
        if not User.query.filter_by(email='demo@lifesync.ai').first():
            hashed = bcrypt.hashpw(b'demo1234', bcrypt.gensalt()).decode()
            demo = User(name='Demo Student', email='demo@lifesync.ai', password_hash=hashed)
            db.session.add(demo)
            db.session.commit()
            seed_sample_data(demo.id)
            print('Demo account created: demo@lifesync.ai / demo1234')
    app.run(debug=True, port=5000)
