from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from functools import wraps

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-change-this'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///todo_teams.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Database Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    # Enhanced profile fields
    full_name = db.Column(db.String(200))
    bio = db.Column(db.Text)
    department = db.Column(db.String(100))
    job_title = db.Column(db.String(100))
    avatar_url = db.Column(db.String(500))
    phone = db.Column(db.String(20))
    timezone = db.Column(db.String(50), default='UTC')
    notification_preferences = db.Column(db.String(500), default='email,in_app')
    last_login = db.Column(db.DateTime)
    is_active = db.Column(db.Boolean, default=True)
    
class Team(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    created_by = db.Column(db.Integer, db.ForeignKey('user.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
class TeamMember(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    team_id = db.Column(db.Integer, db.ForeignKey('team.id'))
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    role = db.Column(db.String(20), default='member')
    joined_at = db.Column(db.DateTime, default=datetime.utcnow)

class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    status = db.Column(db.String(20), default='todo')
    priority = db.Column(db.String(20), default='medium')
    due_date = db.Column(db.DateTime)
    team_id = db.Column(db.Integer, db.ForeignKey('team.id'))
    assigned_to = db.Column(db.Integer, db.ForeignKey('user.id'))
    created_by = db.Column(db.Integer, db.ForeignKey('user.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime)
    # Enhanced task fields
    estimated_hours = db.Column(db.Integer)
    actual_hours = db.Column(db.Integer)
    progress = db.Column(db.Integer, default=0)  # 0-100%
    labels = db.Column(db.String(500))  # Comma-separated tags

class TaskComment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    task_id = db.Column(db.Integer, db.ForeignKey('task.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    edited_at = db.Column(db.DateTime)

class TaskAttachment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    task_id = db.Column(db.Integer, db.ForeignKey('task.id'), nullable=False)
    uploaded_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    filename = db.Column(db.String(255), nullable=False)
    original_filename = db.Column(db.String(255), nullable=False)
    file_size = db.Column(db.Integer)
    file_type = db.Column(db.String(100))
    upload_path = db.Column(db.String(500), nullable=False)
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)

class Notification(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    type = db.Column(db.String(50), nullable=False)  # task_assigned, task_due, comment_added, etc.
    related_id = db.Column(db.Integer)  # ID of related task, team, etc.
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class ActivityLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    action = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    entity_type = db.Column(db.String(50))  # task, team, user
    entity_id = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# Login required decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login first', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Routes
@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        
        if User.query.filter_by(username=username).first():
            flash('Username already exists', 'danger')
            return redirect(url_for('register'))
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered', 'danger')
            return redirect(url_for('register'))
        
        hashed_password = generate_password_hash(password)
        new_user = User(username=username, email=email, password=hashed_password)
        db.session.add(new_user)
        db.session.commit()
        
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        user = User.query.filter_by(username=username).first()
        
        if user and check_password_hash(user.password, password):
            session['user_id'] = user.id
            session['username'] = user.username
            
            # Update last login
            user.last_login = datetime.utcnow()
            db.session.commit()
            
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password', 'danger')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully', 'info')
    return redirect(url_for('login'))

# Helper functions
def log_activity(user_id, action, description, entity_type=None, entity_id=None):
    """Log user activity"""
    activity = ActivityLog(
        user_id=user_id,
        action=action,
        description=description,
        entity_type=entity_type,
        entity_id=entity_id
    )
    db.session.add(activity)

def create_notification(user_id, title, message, notification_type, related_id=None):
    """Create a notification for a user"""
    notification = Notification(
        user_id=user_id,
        title=title,
        message=message,
        type=notification_type,
        related_id=related_id
    )
    db.session.add(notification)

@app.route('/profile')
@login_required
def profile():
    user = User.query.get(session['user_id'])
    # Get user's activity
    activities = ActivityLog.query.filter_by(user_id=user.id).order_by(ActivityLog.created_at.desc()).limit(10).all()
    # Get user's tasks statistics
    total_tasks = Task.query.filter_by(assigned_to=user.id).count()
    completed_tasks = Task.query.filter_by(assigned_to=user.id, status='completed').count()
    
    return render_template('profile.html', user=user, activities=activities, 
                         total_tasks=total_tasks, completed_tasks=completed_tasks)

@app.route('/profile/edit', methods=['GET', 'POST'])
@login_required
def edit_profile():
    user = User.query.get(session['user_id'])
    
    if request.method == 'POST':
        user.full_name = request.form.get('full_name', '')
        user.bio = request.form.get('bio', '')
        user.department = request.form.get('department', '')
        user.job_title = request.form.get('job_title', '')
        user.phone = request.form.get('phone', '')
        user.timezone = request.form.get('timezone', 'UTC')
        user.notification_preferences = ','.join(request.form.getlist('notifications'))
        
        db.session.commit()
        log_activity(user.id, 'profile_updated', 'Updated profile information')
        db.session.commit()
        
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('profile'))
    
    return render_template('edit_profile.html', user=user)

@app.route('/notifications')
@login_required
def notifications():
    page = request.args.get('page', 1, type=int)
    notifications = Notification.query.filter_by(user_id=session['user_id']).order_by(
        Notification.created_at.desc()
    ).paginate(page=page, per_page=20, error_out=False)
    
    return render_template('notifications.html', notifications=notifications)

@app.route('/notifications/<int:notification_id>/read')
@login_required
def mark_notification_read(notification_id):
    notification = Notification.query.filter_by(
        id=notification_id, user_id=session['user_id']
    ).first_or_404()
    
    notification.is_read = True
    db.session.commit()
    
    return redirect(url_for('notifications'))

@app.route('/analytics')
@login_required
def analytics():
    user_id = session['user_id']
    
    # Get user's teams
    team_memberships = TeamMember.query.filter_by(user_id=user_id).all()
    team_ids = [tm.team_id for tm in team_memberships]
    
    # Task statistics
    total_tasks = Task.query.filter_by(assigned_to=user_id).count()
    completed_tasks = Task.query.filter_by(assigned_to=user_id, status='completed').count()
    overdue_tasks = Task.query.filter(
        Task.assigned_to == user_id,
        Task.status != 'completed',
        Task.due_date < datetime.utcnow()
    ).count()
    
    # Team statistics
    team_stats = []
    for team_id in team_ids:
        team = Team.query.get(team_id)
        team_tasks = Task.query.filter_by(team_id=team_id).count()
        team_completed = Task.query.filter_by(team_id=team_id, status='completed').count()
        team_stats.append({
            'team': team,
            'total_tasks': team_tasks,
            'completed_tasks': team_completed,
            'completion_rate': (team_completed / team_tasks * 100) if team_tasks > 0 else 0
        })
    
    # Priority distribution
    priority_stats = {
        'high': Task.query.filter_by(assigned_to=user_id, priority='high').count(),
        'medium': Task.query.filter_by(assigned_to=user_id, priority='medium').count(),
        'low': Task.query.filter_by(assigned_to=user_id, priority='low').count()
    }
    
    # Recent activity
    recent_activities = ActivityLog.query.filter_by(user_id=user_id).order_by(
        ActivityLog.created_at.desc()
    ).limit(10).all()
    
    return render_template('analytics.html', 
                         total_tasks=total_tasks,
                         completed_tasks=completed_tasks,
                         overdue_tasks=overdue_tasks,
                         team_stats=team_stats,
                         priority_stats=priority_stats,
                         recent_activities=recent_activities)

@app.route('/dashboard')
@login_required
def dashboard():
    user_id = session['user_id']
    
    # Get search and filter parameters
    search = request.args.get('search', '')
    status_filter = request.args.get('status', '')
    priority_filter = request.args.get('priority', '')
    team_filter = request.args.get('team', '')
    
    # Get user's tasks with filters
    tasks_query = Task.query.filter_by(assigned_to=user_id)
    
    if search:
        tasks_query = tasks_query.filter(
            Task.title.contains(search) | 
            Task.description.contains(search)
        )
    
    if status_filter:
        tasks_query = tasks_query.filter_by(status=status_filter)
    
    if priority_filter:
        tasks_query = tasks_query.filter_by(priority=priority_filter)
    
    if team_filter:
        tasks_query = tasks_query.filter_by(team_id=team_filter)
    
    my_tasks = tasks_query.all()
    
    # Get user's teams
    team_memberships = TeamMember.query.filter_by(user_id=user_id).all()
    team_ids = [tm.team_id for tm in team_memberships]
    my_teams = Team.query.filter(Team.id.in_(team_ids)).all() if team_ids else []
    
    # Statistics
    total_tasks = Task.query.filter_by(assigned_to=user_id).count()
    completed_tasks = Task.query.filter_by(assigned_to=user_id, status='completed').count()
    pending_tasks = total_tasks - completed_tasks
    
    # Get recent notifications
    unread_notifications = Notification.query.filter_by(
        user_id=user_id, is_read=False
    ).order_by(Notification.created_at.desc()).limit(5).all()
    
    return render_template('dashboard.html', 
                         my_tasks=my_tasks, 
                         my_teams=my_teams,
                         total_tasks=total_tasks,
                         completed_tasks=completed_tasks,
                         pending_tasks=pending_tasks,
                         unread_notifications=unread_notifications,
                         search=search,
                         status_filter=status_filter,
                         priority_filter=priority_filter,
                         team_filter=team_filter)

@app.route('/teams')
@login_required
def teams():
    user_id = session['user_id']
    team_memberships = TeamMember.query.filter_by(user_id=user_id).all()
    team_ids = [tm.team_id for tm in team_memberships]
    my_teams = Team.query.filter(Team.id.in_(team_ids)).all() if team_ids else []
    return render_template('teams.html', teams=my_teams)

@app.route('/team/create', methods=['GET', 'POST'])
@login_required
def create_team():
    if request.method == 'POST':
        name = request.form['name']
        description = request.form.get('description', '')
        
        new_team = Team(name=name, description=description, created_by=session['user_id'])
        db.session.add(new_team)
        db.session.commit()
        
        # Add creator as admin
        team_member = TeamMember(team_id=new_team.id, user_id=session['user_id'], role='admin')
        db.session.add(team_member)
        db.session.commit()
        
        flash('Team created successfully!', 'success')
        return redirect(url_for('teams'))
    
    return render_template('create_team.html')

@app.route('/team/<int:team_id>')
@login_required
def view_team(team_id):
    team = Team.query.get_or_404(team_id)
    
    # Check if user is member
    membership = TeamMember.query.filter_by(team_id=team_id, user_id=session['user_id']).first()
    if not membership:
        flash('You are not a member of this team', 'danger')
        return redirect(url_for('teams'))
    
    # Get team members
    members = db.session.query(User, TeamMember).join(TeamMember).filter(TeamMember.team_id == team_id).all()
    
    # Get team tasks
    tasks = Task.query.filter_by(team_id=team_id).all()
    
    return render_template('view_team.html', team=team, members=members, tasks=tasks, membership=membership)

@app.route('/team/<int:team_id>/add_member', methods=['POST'])
@login_required
def add_member(team_id):
    username = request.form['username']
    
    # Check if requester is admin
    membership = TeamMember.query.filter_by(team_id=team_id, user_id=session['user_id']).first()
    if not membership or membership.role != 'admin':
        flash('Only admins can add members', 'danger')
        return redirect(url_for('view_team', team_id=team_id))
    
    user = User.query.filter_by(username=username).first()
    if not user:
        flash('User not found', 'danger')
        return redirect(url_for('view_team', team_id=team_id))
    
    existing = TeamMember.query.filter_by(team_id=team_id, user_id=user.id).first()
    if existing:
        flash('User is already a member', 'warning')
        return redirect(url_for('view_team', team_id=team_id))
    
    new_member = TeamMember(team_id=team_id, user_id=user.id, role='member')
    db.session.add(new_member)
    db.session.commit()
    
    flash(f'{username} added to team!', 'success')
    return redirect(url_for('view_team', team_id=team_id))

@app.route('/task/create', methods=['GET', 'POST'])
@login_required
def create_task():
    if request.method == 'POST':
        title = request.form['title']
        description = request.form.get('description', '')
        priority = request.form['priority']
        team_id = request.form['team_id']
        assigned_to = request.form.get('assigned_to')
        due_date_str = request.form.get('due_date')
        estimated_hours = request.form.get('estimated_hours', type=int)
        labels = request.form.get('labels', '')
        
        due_date = datetime.strptime(due_date_str, '%Y-%m-%d') if due_date_str else None
        
        new_task = Task(
            title=title,
            description=description,
            priority=priority,
            team_id=team_id,
            assigned_to=assigned_to if assigned_to else None,
            created_by=session['user_id'],
            due_date=due_date,
            estimated_hours=estimated_hours,
            labels=labels
        )
        db.session.add(new_task)
        db.session.commit()
        
        # Log activity
        log_activity(session['user_id'], 'task_created', f'Created task: {title}', 'task', new_task.id)
        
        # Create notification for assigned user
        if assigned_to and int(assigned_to) != session['user_id']:
            assigned_user = User.query.get(assigned_to)
            create_notification(
                assigned_to,
                'New Task Assigned',
                f'You have been assigned a new task: {title}',
                'task_assigned',
                new_task.id
            )
        
        db.session.commit()
        
        flash('Task created successfully!', 'success')
        return redirect(url_for('view_team', team_id=team_id))
    
    # Get user's teams for dropdown
    user_id = session['user_id']
    team_memberships = TeamMember.query.filter_by(user_id=user_id).all()
    team_ids = [tm.team_id for tm in team_memberships]
    teams = Team.query.filter(Team.id.in_(team_ids)).all() if team_ids else []
    
    return render_template('create_task.html', teams=teams)

@app.route('/task/<int:task_id>/complete')
@login_required
def complete_task(task_id):
    task = Task.query.get_or_404(task_id)
    task.status = 'completed'
    task.completed_at = datetime.utcnow()
    db.session.commit()
    flash('Task marked as completed!', 'success')
    return redirect(request.referrer or url_for('dashboard'))

@app.route('/task/<int:task_id>/reopen')
@login_required
def reopen_task(task_id):
    task = Task.query.get_or_404(task_id)
    task.status = 'todo'
    task.completed_at = None
    db.session.commit()
    flash('Task reopened!', 'success')
    return redirect(request.referrer or url_for('dashboard'))

@app.route('/task/<int:task_id>/delete')
@login_required
def delete_task(task_id):
    task = Task.query.get_or_404(task_id)
    if task.created_by != session['user_id']:
        flash('You can only delete your own tasks', 'danger')
        return redirect(request.referrer or url_for('dashboard'))
    
    db.session.delete(task)
    db.session.commit()
    flash('Task deleted!', 'success')
    return redirect(request.referrer or url_for('dashboard'))

@app.route('/api/team/<int:team_id>/members')
@login_required
def get_team_members(team_id):
    """AJAX endpoint to get team members for task assignment"""
    # Check if user is member of this team
    membership = TeamMember.query.filter_by(team_id=team_id, user_id=session['user_id']).first()
    if not membership:
        return {'error': 'Not authorized'}, 403
    
    # Get team members
    members = db.session.query(User, TeamMember).join(TeamMember).filter(TeamMember.team_id == team_id).all()
    
    return {
        'members': [
            {
                'id': user.id,
                'username': user.username,
                'role': member.role
            }
            for user, member in members
        ]
    }

@app.route('/task/<int:task_id>')
@login_required
def view_task(task_id):
    task = Task.query.get_or_404(task_id)
    
    # Check if user has access to this task (team member)
    membership = TeamMember.query.filter_by(team_id=task.team_id, user_id=session['user_id']).first()
    if not membership:
        flash('You do not have access to this task', 'danger')
        return redirect(url_for('dashboard'))
    
    # Get task comments
    comments = db.session.query(TaskComment, User).join(User).filter(
        TaskComment.task_id == task_id
    ).order_by(TaskComment.created_at.asc()).all()
    
    # Get task attachments
    attachments = db.session.query(TaskAttachment, User).join(User).filter(
        TaskAttachment.task_id == task_id
    ).order_by(TaskAttachment.uploaded_at.desc()).all()
    
    # Get assigned user info
    assigned_user = User.query.get(task.assigned_to) if task.assigned_to else None
    created_user = User.query.get(task.created_by)
    
    return render_template('view_task.html', task=task, comments=comments, 
                         attachments=attachments, assigned_user=assigned_user, 
                         created_user=created_user, membership=membership)

@app.route('/task/<int:task_id>/comment', methods=['POST'])
@login_required
def add_comment(task_id):
    task = Task.query.get_or_404(task_id)
    
    # Check access
    membership = TeamMember.query.filter_by(team_id=task.team_id, user_id=session['user_id']).first()
    if not membership:
        flash('You do not have access to this task', 'danger')
        return redirect(url_for('dashboard'))
    
    content = request.form.get('content', '').strip()
    if not content:
        flash('Comment cannot be empty', 'warning')
        return redirect(url_for('view_task', task_id=task_id))
    
    comment = TaskComment(
        task_id=task_id,
        user_id=session['user_id'],
        content=content
    )
    db.session.add(comment)
    
    # Log activity
    log_activity(session['user_id'], 'comment_added', f'Added comment to task: {task.title}', 'task', task_id)
    
    # Notify task assignee and creator (if different from commenter)
    users_to_notify = set()
    if task.assigned_to and task.assigned_to != session['user_id']:
        users_to_notify.add(task.assigned_to)
    if task.created_by != session['user_id']:
        users_to_notify.add(task.created_by)
    
    for user_id in users_to_notify:
        create_notification(
            user_id,
            'New Comment',
            f'New comment on task: {task.title}',
            'comment_added',
            task_id
        )
    
    db.session.commit()
    flash('Comment added successfully!', 'success')
    return redirect(url_for('view_task', task_id=task_id))

@app.route('/task/<int:task_id>/progress', methods=['POST'])
@login_required
def update_progress(task_id):
    task = Task.query.get_or_404(task_id)
    
    # Check if user can update (assigned to them or they created it)
    if task.assigned_to != session['user_id'] and task.created_by != session['user_id']:
        flash('You can only update progress on your own tasks', 'danger')
        return redirect(url_for('view_task', task_id=task_id))
    
    progress = request.form.get('progress', type=int)
    actual_hours = request.form.get('actual_hours', type=int)
    
    if progress is not None:
        task.progress = max(0, min(100, progress))
    if actual_hours is not None:
        task.actual_hours = actual_hours
    
    # Auto-complete if progress is 100%
    if task.progress == 100 and task.status != 'completed':
        task.status = 'completed'
        task.completed_at = datetime.utcnow()
        
        # Log activity
        log_activity(session['user_id'], 'task_completed', f'Completed task: {task.title}', 'task', task_id)
        
        # Notify creator if different
        if task.created_by != session['user_id']:
            create_notification(
                task.created_by,
                'Task Completed',
                f'Task completed: {task.title}',
                'task_completed',
                task_id
            )
    
    db.session.commit()
    flash('Progress updated successfully!', 'success')
    return redirect(url_for('view_task', task_id=task_id))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)