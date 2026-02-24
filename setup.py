from app import create_app, db
from app.models import User

app = create_app()

def setup():
    with app.app_context():
        print("Creating database tables...")
        db.create_all()
        
        if not User.query.filter_by(username='admin').first():
            print("Creating default admin user...")
            admin = User(username='admin', email='admin@clinic.com', role='admin')
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            print("Admin user created (username: admin, password: admin123)")
        else:
            print("Admin user already exists.")
            
        print("Setup complete.")

if __name__ == "__main__":
    setup()
