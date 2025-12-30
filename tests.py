from app import app, db, User, ExerciseCategory, Equipment, WorkoutLog, init_db
from werkzeug.security import generate_password_hash
import random
from datetime import datetime, timedelta

def run_tests():
    print("Initializing Database...")
    if not app.config['SQLALCHEMY_DATABASE_URI'].startswith("sqlite"):
         app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///test_db.sqlite'
    
    # Force removal of test db if exists for clean state (optional, here we just init)
    # in a real scenario we might drop_all
    with app.app_context():
        db.create_all()
        # Seed categories if not present
        if not ExerciseCategory.query.first():
             init_db()
        
        print("Database initialized.")

        # 1. Create Dummy User
        username = "testuser"
        if not User.query.filter_by(username=username).first():
            print(f"Creating user: {username}")
            user = User(
                username=username,
                password_hash=generate_password_hash("password"),
                height=175.0,
                weight=70.0,
                age=25,
                goal="Fitness"
            )
            db.session.add(user)
            db.session.commit()
        else:
            user = User.query.filter_by(username=username).first()
            print(f"User {username} already exists.")

        # 2. Generate Dummy Workout Logs
        print("Generating dummy workout logs...")
        categories = ExerciseCategory.query.all()
        equipment = Equipment.query.all()
        
        if not categories or not equipment:
            print("Error: Categories or Equipment not seeded!")
            return

        for i in range(10):
            # Random date in the last 7 days
            days_ago = random.randint(0, 7)
            log_date = datetime.now() - timedelta(days=days_ago)
            
            log = WorkoutLog(
                user_id=user.id,
                category_id=random.choice(categories).id,
                equipment_id=random.choice(equipment).id,
                reps=random.randint(5, 15),
                sets=random.randint(3, 5),
                timestamp=log_date
            )
            db.session.add(log)
        
        db.session.commit()
        print("Dummy logs created.")

        # 3. Verify Data
        logs_count = WorkoutLog.query.filter_by(user_id=user.id).count()
        print(f"Total Workout Logs for {username}: {logs_count}")
        
        if logs_count > 0:
            print("VERIFICATION SUCCESS: Data logging works.")
        else:
            print("VERIFICATION FAILED: No logs found.")

        # Check Aggregation logic
        logs = WorkoutLog.query.filter_by(user_id=user.id).all()
        total_sets = sum(l.sets for l in logs)
        print(f"Total Sets Recorded: {total_sets}")

if __name__ == "__main__":
    run_tests()
