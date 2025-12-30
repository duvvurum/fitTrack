from flask import Flask, render_template, redirect, url_for, flash, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, ExerciseCategory, Equipment, WorkoutLog, seed_data
from datetime import datetime
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-123' 
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'db.sqlite')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

login_manager = LoginManager()
login_manager.login_view = 'auth_login'
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('log_workout'))
    return redirect(url_for('auth_login'))

@app.route('/auth', methods=['GET', 'POST'])
def auth_login():
    if request.method == 'POST':
        if 'login_username' in request.form:
            username = request.form.get('login_username')
            password = request.form.get('login_password')
            user = User.query.filter_by(username=username).first()
            if user and check_password_hash(user.password_hash, password):
                login_user(user)
                return redirect(url_for('log_workout'))
            flash('Invalid username or password')
        elif 'signup_username' in request.form:
            username = request.form.get('signup_username')
            password = request.form.get('signup_password')
            height = request.form.get('height')
            weight = request.form.get('weight')
            age = request.form.get('age')
            goal = request.form.get('goal')

            if User.query.filter_by(username=username).first():
                flash('Username already exists')
            else:
                new_user = User(
                    username=username,
                    password_hash=generate_password_hash(password),
                    height=float(height),
                    weight=float(weight),
                    age=int(age),
                    goal=goal
                )
                db.session.add(new_user)
                db.session.commit()
                login_user(new_user)
                return redirect(url_for('log_workout'))
    
    return render_template('login.html')

@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    if request.method == 'POST':
        current_user.height = float(request.form.get('height'))
        current_user.weight = float(request.form.get('weight'))
        current_user.age = int(request.form.get('age'))
        current_user.goal = request.form.get('goal')
        db.session.commit()
        flash('Profile updated successfully!')
        return redirect(url_for('profile'))
    return render_template('profile.html', user=current_user)

@app.route('/log', methods=['GET', 'POST'])
@login_required
def log_workout():
    if request.method == 'POST':
        category_id = request.form.get('category_id')
        equipment_id = request.form.get('equipment_id')
        reps = request.form.get('reps')
        sets = request.form.get('sets')
        date_str = request.form.get('date')
        
        # Parse date or default to now
        try:
            timestamp = datetime.strptime(date_str, '%Y-%m-%d')
        except (ValueError, TypeError):
            timestamp = datetime.now()

        log = WorkoutLog(
            user_id=current_user.id,
            category_id=int(category_id),
            equipment_id=int(equipment_id),
            reps=int(reps),
            sets=int(sets),
            timestamp=timestamp
        )
        db.session.add(log)
        db.session.commit()
        flash('Workout logged successfully!')
        return redirect(url_for('log_workout'))
    
    categories = ExerciseCategory.query.all()
    equipment = Equipment.query.all()
    today = datetime.now().strftime('%Y-%m-%d')
    return render_template('log.html', categories=categories, equipment=equipment, today=today)

def get_user_report_data(user_id):
    # Aggregate data for table
    # Total sets per body part
    logs = WorkoutLog.query.filter_by(user_id=user_id).all()
    
    category_totals = {}
    total_volume_today = 0
    last_workout_date = "N/A"
    
    today_str = datetime.now().strftime('%Y-%m-%d')
    
    if logs:
        last_workout_date = max(log.timestamp for log in logs).strftime('%Y-%m-%d')
        
        for log in logs:
            cat_name = log.category.name
            category_totals[cat_name] = category_totals.get(cat_name, 0) + log.sets
            
            if log.timestamp.strftime('%Y-%m-%d') == today_str:
                total_volume_today += (log.reps * log.sets)

    # Prepare data for Charts
    # Chart 1: Volume over time (last 7 entries or days)
    # We will sort logs by date
    sorted_logs = sorted(logs, key=lambda x: x.timestamp)
    
    dates = []
    volumes = []
    
    # Group by date for the chart
    volume_by_date = {}
    for log in sorted_logs:
        d = log.timestamp.strftime('%Y-%m-%d')
        vol = log.reps * log.sets
        volume_by_date[d] = volume_by_date.get(d, 0) + vol
        
    dates = list(volume_by_date.keys())
    volumes = list(volume_by_date.values())
    
    return {
        'category_totals': category_totals,
        'last_workout_date': last_workout_date,
        'total_volume_today': total_volume_today,
        'dates': dates,
        'volumes': volumes,
        'logs': logs # Pass logs for other stats if needed
    }

@app.route('/report')
@login_required
def report():
    data = get_user_report_data(current_user.id)
    return render_template('report.html', **data)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth_login'))

@app.route('/admin')
@login_required
def admin_dashboard():
    if not current_user.is_admin:
        flash('Access denied.')
        return redirect(url_for('index'))
    users = User.query.filter_by(is_admin=False).all()
    return render_template('admin_dashboard.html', users=users)

@app.route('/admin/user/<int:user_id>', methods=['GET', 'POST'])
@login_required
def admin_user_detail(user_id):
    if not current_user.is_admin:
        flash('Access denied.')
        return redirect(url_for('index'))
    
    user = User.query.get_or_404(user_id)
    
    if request.method == 'POST':
        suggestion = request.form.get('suggestion')
        user.coach_suggestions = suggestion
        db.session.commit()
        flash('Suggestion updated.')
        return redirect(url_for('admin_user_detail', user_id=user.id))

    # Fetch simple stats for the view
    report_data = get_user_report_data(user.id)
    logs = report_data.pop('logs') # Remove logs from unpacking if not needed directly by template, or keep it.
    # report_data already contains specific stats, but the original view calculated total_workouts separately.
    # We can reuse the logs list we just got.
    total_workouts = len(set(log.timestamp.date() for log in logs))
    
    return render_template('admin_user_detail.html', user=user, total_workouts=total_workouts, **report_data)

def init_db():
    with app.app_context():
        db.create_all()
        seed_data()

if __name__ == '__main__':
    basedir = os.path.abspath(os.path.dirname(__file__))
    if not os.path.exists(os.path.join(basedir, 'db.sqlite')):
        init_db()
    app.run(debug=True)
