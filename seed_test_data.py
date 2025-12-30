
from app import app, db, User, WorkoutLog, ExerciseCategory, Equipment
from werkzeug.security import generate_password_hash
from datetime import datetime, timedelta
import random

def seed_test_data():
    with app.app_context():
        print("Starting data seeding...")
        
        # 1. Ensure Categories and Equipment exist (in case DB was empty)
        # Re-using seed_data would be ideal but let's just ensure basic ones exist
        categories = ExerciseCategory.query.all()
        equipment = Equipment.query.all()
        
        if not categories or not equipment:
            print("Categories or Equipment missing. Please run the main app usage first or init_db.")
            from models import seed_data
            seed_data()
            categories = ExerciseCategory.query.all()
            equipment = Equipment.query.all()
            
        
        test_users = [
            {"username": "Alice", "h": 165, "w": 60, "age": 28, "goal": "Fitness"},
            {"username": "Bob", "h": 180, "w": 85, "age": 32, "goal": "Muscle Gain"},
            {"username": "Charlie", "h": 175, "w": 70, "age": 25, "goal": "Endurance"},
            {"username": "Diana", "h": 170, "w": 65, "age": 30, "goal": "Weight Loss"},
            {"username": "Eve", "h": 160, "w": 55, "age": 22, "goal": "Strength"},
        ]
        
        created_count = 0
        
        for u_data in test_users:
            user = User.query.filter_by(username=u_data['username']).first()
            if not user:
                user = User(
                    username=u_data['username'],
                    password_hash=generate_password_hash('password123'),
                    height=u_data['h'],
                    weight=u_data['w'],
                    age=u_data['age'],
                    goal=u_data['goal']
                )
                db.session.add(user)
                db.session.commit()
                print(f"Created user: {u_data['username']}")
                created_count += 1
            else:
                print(f"User {u_data['username']} already exists. skipping creation, will add logs.")
            
            # Generate logs for the last 7 days
            print(f"  Generating logs for {u_data['username']}...")
            today = datetime.now()
            
            for i in range(7):
                day_offset = 7 - i # 7 days ago, 6 days ago...
                log_date = today - timedelta(days=day_offset)
                
                # Randomly decide if they worked out this day (80% chance)
                if random.random() > 0.2:
                    # 2 to 4 exercises per workout
                    num_exercises = random.randint(2, 4)
                    
                    for _ in range(num_exercises):
                        cat = random.choice(categories)
                        eq = random.choice(equipment)
                        
                        log = WorkoutLog(
                            user_id=user.id,
                            category_id=cat.id,
                            equipment_id=eq.id,
                            reps=random.randint(8, 15),
                            sets=random.randint(3, 5),
                            timestamp=log_date
                        )
                        db.session.add(log)
            
            db.session.commit()
        
        print(f"Seeding complete. Created {created_count} new users.")

if __name__ == "__main__":
    seed_test_data()
