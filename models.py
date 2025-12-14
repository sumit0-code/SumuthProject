from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin

db = SQLAlchemy()

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(60), nullable=False)
    role = db.Column(db.String(10), nullable=False, default='student') # student, admin
    department = db.Column(db.String(50)) # For students
    year = db.Column(db.String(10)) # For students
    registrations = db.relationship('Registration', backref='student', lazy=True)

    def __repr__(self):
        return f"User('{self.username}', '{self.email}', '{self.role}')"

class Event(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    date_time = db.Column(db.DateTime, nullable=False)
    venue = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50), nullable=False)
    max_participants = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(20), nullable=False, default='open') # open, closed, cancelled
    registrations = db.relationship('Registration', backref='event', lazy=True)

    def __repr__(self):
        return f"Event('{self.title}', '{self.date_time}')"

class Registration(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    event_id = db.Column(db.Integer, db.ForeignKey('event.id'), nullable=False)
    registration_date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    def __repr__(self):
        return f"Registration('{self.user_id}', '{self.event_id}')"
