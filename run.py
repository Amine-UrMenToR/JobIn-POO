import sys
import os

# Add the directory containing this script to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models import User, Appointment

app = create_app()

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        # Create a default admin if not exists
        if not User.query.filter_by(role='admin').first():
            from werkzeug.security import generate_password_hash
            default_admin = User(username='admin', email='admin@clinic.com', role='admin')
            default_admin.set_password('admin')
            db.session.add(default_admin)
            db.session.commit()
            print("Created default admin: admin/admin")
    app.run(debug=True)
