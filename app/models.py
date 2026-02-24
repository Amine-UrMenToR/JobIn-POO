from app import db, login_manager
from flask_login import UserMixin
from datetime import datetime

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128))
    role = db.Column(db.String(20), nullable=False) # 'patient', 'doctor', 'admin'
    is_banned = db.Column(db.Boolean, default=False)

    appointments_patient = db.relationship('Appointment', foreign_keys='Appointment.patient_id', backref='patient', lazy='dynamic')
    appointments_doctor = db.relationship('Appointment', foreign_keys='Appointment.doctor_id', backref='doctor', lazy='dynamic')

    def set_password(self, password):
        from werkzeug.security import generate_password_hash
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        from werkzeug.security import check_password_hash
        return check_password_hash(self.password_hash, password)

class Appointment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True) # Initially null until accepted? Or maybe patient chooses doctor. 
    # Requirement: "Patients must be able to choose an available date, and doctors must be able to accept the appointment."
    # Use Case A: Patient proposes a date, any doctor accepts.
    # Use Case B: Patient sees slots from a doctor and books.
    
    # Let's go with: Patient proposes a date (and maybe chooses a doctor if we list them, but let's keep it simple first: Patient requests a date). 
    # Actually, usually doctors have slots. 
    # "Patients must be able to choose an available date" implies there are slots. 
    # "Doctors must be able to accept" implies a handshake.
    
    # Interpretation:
    # 1. Doctor creates "Availability" (or we just assume generic slots).
    # 2. Patient sees "Available Date".
    # 3. Patient books.
    # 4. Doctor accepts.
    
    # Simpler Interpretation: 
    # Patient requests an appointment for a date.
    # Doctor sees request and accepts.
    
    date_time = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(20), default='pending') # pending, accepted, rejected
    reason = db.Column(db.String(200))

    def __repr__(self):
        return f'<Appointment {self.id} {self.date_time}>'

class Availability(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    doctor_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    start_time = db.Column(db.DateTime, nullable=False)
    end_time = db.Column(db.DateTime, nullable=False)
    is_booked = db.Column(db.Boolean, default=False)

    doctor = db.relationship('User', backref='availabilities')

class Message(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    recipient_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    body = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, index=True, default=datetime.utcnow)
    read = db.Column(db.Boolean, default=False)

    sender = db.relationship('User', foreign_keys=[sender_id], backref='sent_messages')
    recipient = db.relationship('User', foreign_keys=[recipient_id], backref='received_messages')

    def __repr__(self):
        return f'<Message {self.body}>'
