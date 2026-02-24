import sys
import os
from datetime import datetime, timedelta

# Add the directory containing this script to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models import User, Appointment, Availability, Message

def verify():
    app = create_app()
    with app.app_context():
        # Setup
        print("Setting up test data...")
        db.create_all()
        
        # Create Users
        admin = User.query.filter_by(username='admin_test').first()
        if not admin:
            admin = User(username='admin_test', email='admin_test@example.com', role='admin')
            admin.set_password('password')
            db.session.add(admin)
            
        doctor = User.query.filter_by(username='doctor_test').first()
        if not doctor:
            doctor = User(username='doctor_test', email='doctor_test@example.com', role='doctor')
            doctor.set_password('password')
            db.session.add(doctor)
            
        patient = User.query.filter_by(username='patient_test').first()
        if not patient:
            patient = User(username='patient_test', email='patient_test@example.com', role='patient')
            patient.set_password('password')
            db.session.add(patient)
            
        db.session.commit()
        print("Users created/verified.")
        
        # Test Availability
        print("\nTesting Availability...")
        # Clear existing for test
        Availability.query.filter_by(doctor_id=doctor.id).delete()
        
        start_time = datetime.now() + timedelta(days=1, hours=10)
        end_time = start_time + timedelta(hours=1)
        
        avail = Availability(doctor_id=doctor.id, start_time=start_time, end_time=end_time)
        db.session.add(avail)
        db.session.commit()
        
        assert Availability.query.filter_by(doctor_id=doctor.id).count() == 1
        print("Availability created successfully.")
        
        # Test Booking
        print("\nTesting Booking...")
        slot = Availability.query.filter_by(doctor_id=doctor.id).first()
        
        # Patient books
        appointment = Appointment(
            patient_id=patient.id,
            doctor_id=slot.doctor_id,
            date_time=slot.start_time,
            reason="Test Appointment",
            status='pending'
        )
        slot.is_booked = True
        db.session.add(appointment)
        db.session.commit()
        
        assert slot.is_booked == True
        assert Appointment.query.filter_by(patient_id=patient.id, doctor_id=doctor.id).count() >= 1
        print("Booking successful.")
        
        # Test Chat
        print("\nTesting Chat...")
        msg = Message(sender_id=patient.id, recipient_id=doctor.id, body="Hello Doctor!")
        db.session.add(msg)
        db.session.commit()
        
        fetched_msg = Message.query.filter_by(sender_id=patient.id, recipient_id=doctor.id).first()
        assert fetched_msg.body == "Hello Doctor!"
        print("Chat message sent and retrieved.")
        
        # Test Admin Stats
        print("\nTesting Admin Stats...")
        total_patients = User.query.filter_by(role='patient').count()
        assert total_patients >= 1
        print(f"Admin stats check passed. Total patients: {total_patients}")
        
        print("\nAll verification steps passed!")

if __name__ == "__main__":
    verify()
