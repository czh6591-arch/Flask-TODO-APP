from flask import Blueprint, redirect, request, url_for, render_template, session, flash
from app import db
from app.models import Task, User

tasks_bp = Blueprint('tasks', __name__)

@tasks_bp.route('/')
def view_tasks():
    if 'user' not in session:
        return redirect(url_for('auth.login'))
    
    user = User.query.filter_by(username=session['user']).first()
    if not user:
        flash('User not fould. Please log in again.', 'error' )
        return redirect(url_for('auth.logout'))
    # Query all tasks for the user
    tasks = Task.query.filter_by(user_id=user.id).all()
    
    # Custom sort based on the specified rules
    def sort_key(task):
        # Status priority: Working > Pending > Done
        status_order = {'Working': 0, 'Pending': 1, 'Done': 2}
        # Priority order: High > Medium > Low
        priority_order = {'High': 0, 'Medium': 1, 'Low': 2}
        return (
            status_order.get(task.status, 3),  # Use 3 for unknown status
            priority_order.get(task.priority, 3),  # Use 3 for unknown priority
            task.id
        )
    
    # Sort tasks using the custom key
    tasks.sort(key=sort_key)
    
    return render_template('tasks.html', tasks=tasks)

@tasks_bp.route('/add', methods=['POST'])
def add_task():
    if 'user' not in session:
        return redirect(url_for('auth.login'))
    
    title = request.form.get('title')
    priority = request.form.get('priority', 'Medium')  # Default to Medium if not provided
    if title:
        user = User.query.filter_by(username=session['user']).first()
        new_task = Task(title=title, status='Pending', priority=priority, user_id=user.id)
        db.session.add(new_task)
        db.session.commit()
        flash('Task added successfully!', 'success')
    return redirect(url_for('tasks.view_tasks'))

@tasks_bp.route('/toggle/<int:task_id>', methods=['POST'])
def toggle_status(task_id):
    user = User.query.filter_by(username=session['user']).first()
    task = Task.query.filter_by(id=task_id, user_id=user.id).first()
    if task:
        # Always lower-case for comparison, but set status as title case
        if task.status.lower() == 'pending':
            task.status = 'Working'
        elif task.status.lower() == 'working':
            task.status = 'Done'
        else:
            task.status = 'Pending'
        print(f"Task {task.id} new status: {task.status}")  # For debugging
        db.session.commit()
    return redirect(url_for('tasks.view_tasks'))


@tasks_bp.route('/clear', methods=['POST'])
def clear_tasks():
    user = User.query.filter_by(username=session['user']).first()
    Task.query.filter_by(user_id=user.id).delete()
    db.session.commit()
    flash('All tasks cleared!', 'info')
    return redirect(url_for('tasks.view_tasks'))

@tasks_bp.route('/edit_priority/<int:task_id>', methods=['POST'])
def edit_priority(task_id):
    if 'user' not in session:
        return redirect(url_for('auth.login'))
    user = User.query.filter_by(username=session['user']).first()
    task = Task.query.filter_by(id=task_id, user_id=user.id).first()
    if task:
        new_priority = request.form.get('priority')
        if new_priority in ['High', 'Medium', 'Low']:
            task.priority = new_priority
            db.session.commit()
            flash('Task priority updated!', 'success')
        else:
            flash('Invalid priority value.', 'error')
    return redirect(url_for('tasks.view_tasks'))

@tasks_bp.route('/delete/<int:task_id>', methods=['POST'])
def delete_task(task_id):
    if 'user' not in session:
        return redirect(url_for('auth.login'))
    user = User.query.filter_by(username=session['user']).first()
    if not user:
        flash('User not found. Please log in again.', 'error')
        return redirect(url_for('auth.logout'))
    # Ensure only the owner can delete the task
    task = Task.query.filter_by(id=task_id, user_id=user.id).first()
    if task:
        db.session.delete(task)
        db.session.commit()
        flash('Task deleted.', 'info')
    else:
        flash('Task not found or not authorized.', 'error')
    return redirect(url_for('tasks.view_tasks'))
