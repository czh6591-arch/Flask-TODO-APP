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
    tasks = Task.query.filter_by(user_id=user.id).all()
    return render_template('tasks.html', tasks=tasks)

@tasks_bp.route('/add', methods=['POST'])
def add_task():
    if 'user' not in session:
        return redirect(url_for('auth.login'))
    
    title = request.form.get('title')
    content = request.form.get('content', '')
    tags = request.form.get('tags', '')
    
    if title:
        user = User.query.filter_by(username=session['user']).first()
        new_task = Task(
            title=title,
            content=content,
            tags=tags,
            status='Pending',
            user_id=user.id
        )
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

@tasks_bp.route('/search', methods=['GET', 'POST'])
def search_tasks():
    if 'user' not in session:
        return redirect(url_for('auth.login'))
    user = User.query.filter_by(username=session['user']).first()
    
    search_query = ''
    tasks = []
    
    if request.method == 'POST':
        search_query = request.form.get('search', '').strip()
        
        # 调试信息
        print(f"Search query received: '{search_query}'")
        print(f"Request form data: {request.form}")
        
        if search_query:
            # 构建搜索条件：按标题、内容、标签模糊匹配
            # 使用更健壮的方式处理可能的空值
            search_conditions = []
            
            # 标题模糊匹配
            search_conditions.append(Task.title.ilike(f'%{search_query}%'))
            
            # 内容模糊匹配（处理可能的空值）
            search_conditions.append(Task.content.ilike(f'%{search_query}%'))
            
            # 标签模糊匹配（处理可能的空值）
            search_conditions.append(Task.tags.ilike(f'%{search_query}%'))
            
            # 合并搜索条件
            search_conditions = db.or_(*search_conditions)
            
            # 获取符合条件的任务，并按创建时间排序
            tasks = Task.query.filter(
                Task.user_id == user.id,
                search_conditions
            ).order_by(Task.created_at.desc()).all()
            
            print(f"Found {len(tasks)} tasks for query: '{search_query}'")
            
            if not tasks:
                flash(f'No tasks found for "{search_query}"', 'info')
        else:
            flash('Please enter a search term', 'warning')
    
    return render_template('search.html', tasks=tasks, search_query=search_query)
