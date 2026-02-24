from flask import Blueprint, render_template, request, flash, redirect, url_for, jsonify
from flask_login import login_required, current_user
from app import db
from app.models import Appointment, Availability
from datetime import datetime
from sqlalchemy import func

patient_bp = Blueprint('patient', __name__)

@patient_bp.route('/dashboard')
@login_required
def dashboard():
    if current_user.role != 'patient':
        flash('Access denied.')
        return redirect(url_for('main.index'))
    
    my_appointments = Appointment.query.filter_by(patient_id=current_user.id).order_by(Appointment.date_time).all()
    # List view still useful for near term
    available_slots = Availability.query.filter_by(is_booked=False).filter(Availability.start_time > datetime.now()).order_by(Availability.start_time).limit(5).all()
    return render_template('patient/dashboard.html', appointments=my_appointments, slots=available_slots)

@patient_bp.route('/calendar')
@login_required
def calendar():
    if current_user.role != 'patient':
        return redirect(url_for('main.index'))
    return render_template('patient/calendar.html')

@patient_bp.route('/api/availability')
@login_required
def get_availability_api():
    if current_user.role != 'patient':
        return jsonify([])
    
    # Aggregate availability by date
    # This is a bit complex in pure SQLAlcheny without raw SQL for SQLite date extraction, 
    # so we'll fetch all future slots and process in python for simplicity (dataset likely small)
    
    slots = Availability.query.filter(Availability.start_time >= datetime.now()).all()
    
    date_status = {} # date_str -> {has_available: bool}
    
    for slot in slots:
        date_str = slot.start_time.strftime('%Y-%m-%d')
        if date_str not in date_status:
            date_status[date_str] = {'available': 0, 'total': 0}
        
        date_status[date_str]['total'] += 1
        if not slot.is_booked:
            date_status[date_str]['available'] += 1
            
    events = []
    for date_str, stats in date_status.items():
        if stats['available'] > 0:
            events.append({
                'title': f"{stats['available']} Available",
                'start': date_str,
                'display': 'background',
                'backgroundColor': '#d1fae5', # Light green
                'classNames': ['cursor-pointer']
            })
            # Add a visual event title too
            events.append({
                'title': f"{stats['available']} Slots",
                'start': date_str,
                'backgroundColor': 'green',
                'borderColor': 'green'
            })
        else:
             events.append({
                'title': 'Full',
                'start': date_str,
                'backgroundColor': 'red',
                'borderColor': 'red'
            })
            
    return jsonify(events)

@patient_bp.route('/api/slots')
@login_required
def get_slots_api():
    if current_user.role != 'patient':
        return jsonify([])
        
    date_str = request.args.get('date')
    if not date_str:
        return jsonify([])
        
    try:
        query_date = datetime.strptime(date_str, '%Y-%m-%d')
        # Filter for this day
        next_day = query_date.replace(hour=23, minute=59, second=59)
        
        slots = Availability.query.filter(
            Availability.start_time >= query_date,
            Availability.start_time <= next_day,
            Availability.is_booked == False
        ).order_by(Availability.start_time).all()
        
        result = []
        for slot in slots:
            result.append({
                'id': slot.id,
                'start_time': slot.start_time.strftime('%H:%M'),
                'end_time': slot.end_time.strftime('%H:%M'),
                'doctor_name': slot.doctor.username
            })
            
        return jsonify(result)
    except ValueError:
        return jsonify([])

@patient_bp.route('/book/<int:slot_id>', methods=['POST'])
@login_required
def book_appointment(slot_id):
    if current_user.role != 'patient':
        return redirect(url_for('main.index'))
    
    reason = request.form.get('reason')
    slot = Availability.query.get_or_404(slot_id)
    
    if slot.is_booked:
        flash('This slot has already been booked.')
        return redirect(url_for('patient.dashboard'))
        
    new_appointment = Appointment(
        patient_id=current_user.id,
        doctor_id=slot.doctor_id,
        date_time=slot.start_time,
        reason=reason,
        status='pending'
    )
    
    slot.is_booked = True
    db.session.add(new_appointment)
    db.session.commit()
    
    flash('Appointment requested successfully!')
    return redirect(url_for('patient.dashboard'))
