from flask import Blueprint, render_template, request, flash, redirect, url_for, jsonify
from flask_login import login_required, current_user
from datetime import datetime
from app import db
from app.models import Appointment, Availability

doctor_bp = Blueprint('doctor', __name__)

@doctor_bp.route('/dashboard')
@login_required
def dashboard():
    if current_user.role != 'doctor':
        flash('Access denied.')
        return redirect(url_for('main.index'))
    
    # Show pending appointments from all users (since doctor picks them up)
    # And my accepted appointments
    pending_appointments = Appointment.query.filter_by(status='pending').order_by(Appointment.date_time).all()
    
    # Explicitly my appointments (accepted or rejected by me)
    my_appointments = Appointment.query.filter_by(doctor_id=current_user.id).order_by(Appointment.date_time.desc()).all()
    
    return render_template('doctor/dashboard.html', pending=pending_appointments, history=my_appointments)

@doctor_bp.route('/availability', methods=['GET', 'POST'])
@login_required
def availability():
    if current_user.role != 'doctor':
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        date_str = request.form.get('date')
        start_time_str = request.form.get('start_time')
        end_time_str = request.form.get('end_time')
        
        try:
            start_dt = datetime.strptime(f"{date_str} {start_time_str}", '%Y-%m-%d %H:%M')
            end_dt = datetime.strptime(f"{date_str} {end_time_str}", '%Y-%m-%d %H:%M')
            
            if start_dt < datetime.now():
                flash('Cannot add availability in the past.')
            elif end_dt <= start_dt:
                flash('End time must be after start time.')
            else:
                new_availability = Availability(
                    doctor_id=current_user.id,
                    start_time=start_dt,
                    end_time=end_dt
                )
                db.session.add(new_availability)
                db.session.commit()
                flash('Availability added.')
        except ValueError:
            flash('Invalid date/time format.')
            
    my_availability = Availability.query.filter_by(doctor_id=current_user.id).order_by(Availability.start_time).all()
    return render_template('doctor/availability.html', availabilities=my_availability)

@doctor_bp.route('/availability/<int:id>/delete', methods=['POST'])
@login_required
def delete_availability(id):
    if current_user.role != 'doctor':
        return redirect(url_for('main.index'))
        
    avail = Availability.query.get_or_404(id)
    if avail.doctor_id != current_user.id:
        flash('Unauthorized')
        return redirect(url_for('doctor.availability'))
        
    db.session.delete(avail)
    db.session.commit()
    flash('Availability removed')
    return redirect(url_for('doctor.availability'))

    db.session.commit()
    flash('Availability removed')
    return redirect(url_for('doctor.availability'))

@doctor_bp.route('/calendar')
@login_required
def calendar():
    if current_user.role != 'doctor':
        return redirect(url_for('main.index'))
    return render_template('doctor/calendar.html')

@doctor_bp.route('/add_availability_calendar', methods=['POST'])
@login_required
def add_availability_calendar():
    if current_user.role != 'doctor':
         return redirect(url_for('main.index'))
         
    date_str = request.form.get('date')
    start_time_str = request.form.get('start_time')
    end_time_str = request.form.get('end_time')
    
    try:
        start_dt = datetime.strptime(f"{date_str} {start_time_str}", '%Y-%m-%d %H:%M')
        end_dt = datetime.strptime(f"{date_str} {end_time_str}", '%Y-%m-%d %H:%M')
        
        if start_dt < datetime.now():
            flash('Cannot add availability in the past.')
        elif end_dt <= start_dt:
            flash('End time must be after start time.')
        else:
            new_availability = Availability(
                doctor_id=current_user.id,
                start_time=start_dt,
                end_time=end_dt
            )
            db.session.add(new_availability)
            db.session.commit()
            flash('Availability added.')
    except ValueError:
        flash('Invalid date/time format.')
        
    return redirect(url_for('doctor.calendar'))

@doctor_bp.route('/api/availability')
@login_required
def get_availability_api():
    if current_user.role != 'doctor':
        return jsonify([])
        
    availabilities = Availability.query.filter_by(doctor_id=current_user.id).all()
    events = []
    for avail in availabilities:
        color = 'green' if not avail.is_booked else 'red'
        events.append({
            'id': avail.id,
            'title': 'Available',
            'start': avail.start_time.isoformat(),
            'end': avail.end_time.isoformat(),
            'backgroundColor': color,
            'borderColor': color
        })
    return jsonify(events)

@doctor_bp.route('/api/availability/<int:id>', methods=['DELETE'])
@login_required
def delete_availability_api(id):
    if current_user.role != 'doctor':
        return jsonify({'error': 'Unauthorized'}), 403
        
    avail = Availability.query.get_or_404(id)
    if avail.doctor_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
        
    db.session.delete(avail)
    db.session.commit()
    return jsonify({'success': True})

@doctor_bp.route('/appointment/<int:id>/update', methods=['POST'])
@login_required
def update_appointment(id):
    if current_user.role != 'doctor':
        return redirect(url_for('main.index'))
    
    appointment = Appointment.query.get_or_404(id)
    action = request.form.get('action') # 'accept' or 'reject'
    
    if action == 'accept':
        appointment.status = 'accepted'
        appointment.doctor_id = current_user.id
        flash(f'Appointment accepted for {appointment.date_time}')
    elif action == 'reject':
        appointment.status = 'rejected'
        appointment.doctor_id = current_user.id # Doctor takes responsibility for rejection
        flash(f'Appointment rejected')
    
    db.session.commit()
    return redirect(url_for('doctor.dashboard'))
