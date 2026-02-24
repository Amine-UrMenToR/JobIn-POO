from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_login import login_required, current_user
from app import db
from app.models import User, Message
from sqlalchemy import or_, and_

chat_bp = Blueprint('chat', __name__)

@chat_bp.route('/')
@login_required
def index():
    # List of users to chat with. 
    # For simplicity, if I am a patient, I see all doctors.
    # If I am a doctor, I see all patients.
    # In a real app, might constrain this to only those with appointments.
    
    if current_user.role == 'patient':
        users = User.query.filter_by(role='doctor').all()
    elif current_user.role == 'doctor':
        users = User.query.filter_by(role='patient').all()
    else:
        users = [] # Admin maybe?
        
    return render_template('chat/index.html', users=users)

@chat_bp.route('/<int:user_id>', methods=['GET', 'POST'])
@login_required
def room(user_id):
    other_user = User.query.get_or_404(user_id)
    
    if request.method == 'POST':
        body = request.form.get('body')
        if body:
            msg = Message(sender_id=current_user.id, recipient_id=user_id, body=body)
            db.session.add(msg)
            db.session.commit()
            return redirect(url_for('chat.room', user_id=user_id))
            
    # Fetch messages between current_user and other_user
    messages = Message.query.filter(
        or_(
            and_(Message.sender_id == current_user.id, Message.recipient_id == user_id),
            and_(Message.sender_id == user_id, Message.recipient_id == current_user.id)
        )
    ).order_by(Message.timestamp).all()
    
    # Mark as read (simple version: mark all received as read)
    for msg in messages:
        if msg.recipient_id == current_user.id and not msg.read:
            msg.read = True
    db.session.commit()
            
    return render_template('chat/room.html', other_user=other_user, messages=messages)
