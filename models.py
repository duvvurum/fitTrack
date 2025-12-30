from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash
from datetime import datetime

db = SQLAlchemy()

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    height = db.Column(db.Float, nullable=False) # In cm or meters, assuming user input
    weight = db.Column(db.Float, nullable=False) # In kg
    age = db.Column(db.Integer, nullable=False)
    goal = db.Column(db.String(50), nullable=False) # Weight Loss, Weight Gain, Fitness
    is_admin = db.Column(db.Boolean, default=False)
    coach_suggestions = db.Column(db.Text, nullable=True)

class ExerciseCategory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)

class Equipment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)

class WorkoutLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('exercise_category.id'), nullable=False)
    equipment_id = db.Column(db.Integer, db.ForeignKey('equipment.id'), nullable=False)
    reps = db.Column(db.Integer, nullable=False)
    sets = db.Column(db.Integer, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.now)

    user = db.relationship('User', backref='logs')
    category = db.relationship('ExerciseCategory')
    equipment = db.relationship('Equipment')

def seed_data():
    categories = ["Shoulder", "Biceps", "Triceps", "Chest", "Core", "Thighs", "Calves"]
    equipment_list = ["Machines", "Barbell", "Dumbbell", "Weightlifting", "Bodyweight"]

    for name in categories:
        if not ExerciseCategory.query.filter_by(name=name).first():
            db.session.add(ExerciseCategory(name=name))
    
    # Create Admin User
    if not User.query.filter_by(username='admin').first():
        admin = User(
            username='admin',
            password_hash=generate_password_hash('admin123'),
            height=175, 
            weight=70, 
            age=30, 
            goal='Admin',
            is_admin=True
        )
        db.session.add(admin) 

    
    for name in equipment_list:
        if not Equipment.query.filter_by(name=name).first():
            db.session.add(Equipment(name=name))
    
    db.session.commit()
