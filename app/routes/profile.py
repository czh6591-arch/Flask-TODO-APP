from flask import Blueprint, session, redirect, url_for, render_template, request, flash
from app.models import User, Task
from app import db

profile_bp = Blueprint('profile', __name__)

@profile_bp.route('/profile')
def profile():
    if 'user' not in session:
        return redirect(url_for('auth.login'))
    user = User.query.filter_by(username=session['user']).first()
    
    # 获取用户任务列表（按创建时间倒序）
    tasks = Task.query.filter_by(user_id=user.id).order_by(Task.created_at.desc()).all()
    
    # 计算任务统计
    total_tasks = len(tasks)
    completed_tasks = len([task for task in tasks if task.status.lower() == 'done'])
    pending_tasks = total_tasks - completed_tasks
    
    return render_template('profile.html', user=user, tasks=tasks, 
                         total_tasks=total_tasks, completed_tasks=completed_tasks, pending_tasks=pending_tasks)

@profile_bp.route('/profile/settings', methods=['GET', 'POST'])
def settings():
    if 'user' not in session:
        return redirect(url_for('auth.login'))
    user = User.query.filter_by(username=session['user']).first()
    
    if request.method == 'POST':
        new_username = request.form.get('username')
        new_email = request.form.get('email')
        
        # 检查用户名是否已存在（排除当前用户）
        if new_username and new_username != user.username:
            existing_user = User.query.filter_by(username=new_username).first()
            if existing_user:
                flash('Username already taken.', 'error')
                return redirect(url_for('profile.settings'))
            user.username = new_username
            session['user'] = new_username  # 更新会话中的用户名
        
        # 检查邮箱是否已存在（排除当前用户）
        if new_email and new_email != user.email:
            existing_email = User.query.filter_by(email=new_email).first()
            if existing_email:
                flash('Email already taken.', 'error')
                return redirect(url_for('profile.settings'))
            user.email = new_email
        
        db.session.commit()
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('profile.profile'))
    
    return render_template('settings.html', user=user)
