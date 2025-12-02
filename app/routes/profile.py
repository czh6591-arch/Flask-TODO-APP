from flask import Blueprint, session, redirect, url_for, render_template, request, flash
from app.models import User, Task
from app import db

profile_bp = Blueprint('profile', __name__)

@profile_bp.route('/profile')
def profile():
    if 'user' not in session:
        return redirect(url_for('auth.login'))
    user = User.query.filter_by(username=session['user']).first()
    
    # 获取用户任务统计
    total_tasks = user.tasks.count()
    completed_tasks = Task.query.filter_by(user_id=user.id, status='Completed').count()
    pending_tasks = total_tasks - completed_tasks
    
    # 获取用户任务列表（按时间倒序）
    tasks = Task.query.filter_by(user_id=user.id).order_by(Task.created_at.desc()).all()
    
    return render_template('profile.html', user=user, tasks=tasks, 
                          total_tasks=total_tasks, completed_tasks=completed_tasks, 
                          pending_tasks=pending_tasks)

@profile_bp.route('/settings', methods=['GET', 'POST'])
def settings():
    if 'user' not in session:
        return redirect(url_for('auth.login'))
    user = User.query.filter_by(username=session['user']).first()
    
    if request.method == 'POST':
        new_username = request.form.get('username')
        new_email = request.form.get('email')
        
        # 检查用户名是否已被使用（排除当前用户）
        if new_username != user.username:
            if User.query.filter_by(username=new_username).first():
                flash('Username already taken, choose another.', 'error')
                return redirect(url_for('profile.settings'))
            
            # 更新用户名
            user.username = new_username
            session['user'] = new_username  # 更新会话中的用户名
        
        # 检查邮箱是否已被使用（排除当前用户）
        if new_email != user.email:
            if User.query.filter_by(email=new_email).first():
                flash('Email already registered, use another.', 'error')
                return redirect(url_for('profile.settings'))
            
            # 更新邮箱
            user.email = new_email
        
        # 保存更改
        db.session.commit()
        flash('Settings updated successfully!', 'success')
        return redirect(url_for('profile.settings'))
    
    return render_template('settings.html', user=user)
