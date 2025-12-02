from flask import Blueprint, session, redirect, url_for, render_template, request, flash
from app.models import User, Task
from app import db

profile_bp = Blueprint('profile', __name__)

@profile_bp.route('/profile')
def profile():
    if 'user' not in session:
        return redirect(url_for('auth.login'))
    user = User.query.filter_by(username=session['user']).first()
    # Calculate task statistics
    completed_tasks = Task.query.filter_by(user_id=user.id, status='Completed').count()
    pending_tasks = Task.query.filter_by(user_id=user.id, status='Pending').count()
    return render_template('profile.html', user=user, completed_tasks=completed_tasks, pending_tasks=pending_tasks)

@profile_bp.route('/settings', methods=['GET', 'POST'])
def settings():
    if 'user' not in session:
        return redirect(url_for('auth.login'))
    user = User.query.filter_by(username=session['user']).first()
    
    if request.method == 'POST':
        new_username = request.form.get('username')
        new_email = request.form.get('email')
        
        # Check if username is already taken by another user
        if new_username != user.username and User.query.filter_by(username=new_username).first():
            flash('Username already taken, choose another.', 'error')
        elif new_email != user.email and User.query.filter_by(email=new_email).first():
            flash('Email already registered, use another.', 'error')
        else:
            # Update user information
            old_username = user.username
            user.username = new_username
            user.email = new_email
            db.session.commit()
            
            # Update session with new username
            if old_username != new_username:
                session['user'] = new_username
            
            flash('Profile updated successfully!', 'success')
            return redirect(url_for('profile.profile'))
    
    return render_template('settings.html', user=user)
