# database/models.py - SQLAlchemy models for LifeSync AI

from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    entries = db.relationship('DailyEntry', backref='user', lazy=True, cascade='all, delete-orphan')
    eco_entries = db.relationship('EcoEntry', backref='user', lazy=True, cascade='all, delete-orphan')

class DailyEntry(db.Model):
    __tablename__ = 'daily_entries'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    date = db.Column(db.Date, nullable=False, default=datetime.utcnow)
    study_hours = db.Column(db.Float, default=0)
    sleep_hours = db.Column(db.Float, default=0)
    exercise_minutes = db.Column(db.Float, default=0)
    screen_time = db.Column(db.Float, default=0)
    stress_level = db.Column(db.Integer, default=5)   # 1-10
    mood = db.Column(db.Integer, default=5)            # 1-10
    water_intake = db.Column(db.Float, default=0)      # litres
    burnout_risk = db.Column(db.Float, default=0)
    productivity_score = db.Column(db.Float, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class EcoEntry(db.Model):
    __tablename__ = 'eco_entries'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    date = db.Column(db.Date, nullable=False, default=datetime.utcnow)
    electricity_kwh = db.Column(db.Float, default=0)
    water_litres = db.Column(db.Float, default=0)
    plastic_items = db.Column(db.Integer, default=0)
    eco_score = db.Column(db.Float, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
