from models import Base, engine, get_db, close_db, User
from utils import hash_password
import os

def init_database():
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("Tables created successfully!")
    
    db = get_db()
    try:
        admin_exists = db.query(User).filter(User.role == 'admin').first()
        if not admin_exists:
            admin_user = User(
                username='admin',
                password_hash=hash_password('admin123'),
                email='admin@parkingapp.com',
                role='admin'
            )
            db.add(admin_user)
            db.commit()
            print("Admin user created successfully!")
            print("Username: admin")
            print("Password: admin123")
        else:
            print("Admin user already exists!")
    except Exception as e:
        print(f"Error creating admin user: {e}")
        db.rollback()
    finally:
        close_db(db)

if __name__ == '__main__':
    init_database()
