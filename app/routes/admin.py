from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import login_required, current_user
from app.models import User, Appointment
from datetime import datetime
from app import db

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/dashboard')
@login_required
def dashboard():
    if current_user.role != 'admin':
        flash('Access denied.')
        return redirect(url_for('main.index'))
    
    total_patients = User.query.filter_by(role='patient').count()
    total_doctors = User.query.filter_by(role='doctor').count()
    total_appointments = Appointment.query.count()
    pending_appointments = Appointment.query.filter_by(status='pending').count()
    
    users = User.query.all()
    recent_appointments = Appointment.query.order_by(Appointment.date_time.desc()).limit(10).all()
    
    return render_template('admin/dashboard.html', 
                           total_patients=total_patients,
                           total_doctors=total_doctors,
                           total_appointments=total_appointments,
                           pending_appointments=pending_appointments,
                           users=users,
                           recent_appointments=recent_appointments)

@admin_bp.route('/user/<int:id>/ban', methods=['POST'])
@login_required
def ban_user(id):
    if current_user.role != 'admin':
        return redirect(url_for('main.index'))
    
    user = User.query.get_or_404(id)
    if user.role == 'admin':
        flash('Cannot ban an admin.')
    else:
        user.is_banned = True
        db.session.commit()
        flash(f'User {user.username} has been banned.')
        
    return redirect(url_for('admin.dashboard'))

@admin_bp.route('/user/<int:id>/unban', methods=['POST'])
@login_required
def unban_user(id):
    if current_user.role != 'admin':
        return redirect(url_for('main.index'))
    
    user = User.query.get_or_404(id)
    user.is_banned = False
    db.session.commit()
    flash(f'User {user.username} has been unbanned.')
        
    return redirect(url_for('admin.dashboard'))

@admin_bp.route('/user/<int:id>/delete', methods=['POST'])
@login_required
def delete_user(id):
    if current_user.role != 'admin':
        return redirect(url_for('main.index'))
    
    user = User.query.get_or_404(id)
    if user.role == 'admin':
        flash('Cannot delete an admin.')
    else:
        db.session.delete(user)
        db.session.commit()
        flash(f'User {user.username} has been deleted.')
        
    return redirect(url_for('admin.dashboard'))
