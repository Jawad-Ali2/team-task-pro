# TeamTask Pro - Project Setup Guide

A comprehensive Flask-based team task management application with advanced features including user profiles, notifications, analytics, and real-time collaboration.

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- Git
- Virtual environment tool (venv, virtualenv, or conda)

### 1. Clone the Repository
```bash
git clone <your-repository-url>
cd team-task-pro
```

### 2. Set Up Virtual Environment
```bash
# Create virtual environment
python -m venv .venv

# Activate virtual environment
# On Windows:
.venv\Scripts\activate

# On macOS/Linux:
source .venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the Application
```bash
python app.py
```

The application will be available at `http://127.0.0.1:5000`

## 📁 Project Structure

```
team-task-pro/
├── app.py                          # Main Flask application
├── requirements.txt                # Python dependencies
├── .gitignore                     # Git ignore rules
├── DATABASE_MIGRATION_GUIDE.md    # Database migration instructions
├── README.md                      # This file
├── instance/                      # SQLite database storage
│   └── todo_teams.db             # Auto-generated database
└── templates/                     # HTML templates
    ├── base.html                  # Base template with navigation
    ├── login.html                 # User login page
    ├── register.html              # User registration page
    ├── dashboard.html             # Main dashboard with search/filters
    ├── profile.html               # User profile display
    ├── edit_profile.html          # Profile editing form
    ├── notifications.html         # Notification center
    ├── analytics.html             # Analytics dashboard
    ├── teams.html                 # Team listing page
    ├── create_team.html           # Team creation form
    ├── view_team.html             # Team details and tasks
    ├── create_task.html           # Task creation form
    └── view_task.html             # Detailed task view with comments
```

## ✨ Features

### 🔐 User Management
- **User Registration & Login** with secure password hashing
- **Enhanced User Profiles** with bio, department, job title, phone
- **Profile Editing** with timezone and notification preferences
- **Activity Tracking** for all user actions

### 👥 Team Collaboration
- **Team Creation & Management** with admin roles
- **Dynamic Member Addition** with role-based permissions
- **Team Performance Analytics** with completion metrics

### 📋 Advanced Task Management
- **Smart Task Creation** with team member assignment via AJAX
- **Task Progress Tracking** (0-100% completion)
- **Priority Management** (High, Medium, Low) with visual indicators
- **Due Date Management** with overdue tracking
- **Task Labels/Tags** for better organization
- **Time Tracking** (estimated vs actual hours)
- **Task Comments** with real-time notifications
- **File Attachment Support** (data models ready)

### 🔔 Notification System
- **In-App Notifications** for task assignments and updates
- **Real-time Alerts** for comments, completions, and assignments
- **Notification Preferences** (email, in-app)
- **Notification Center** with read/unread status

### 📊 Analytics Dashboard
- **Task Completion Statistics** with interactive charts
- **Priority Distribution** analysis
- **Team Performance Metrics** with completion rates
- **Personal Activity Timeline**
- **Data Export** functionality

### 🔍 Search & Filtering
- **Advanced Search** across task titles and descriptions
- **Multi-filter Support** by status, priority, team, assignee
- **Real-time Filtering** on dashboard

### 🎨 Modern UI/UX
- **Glassmorphism Design** with gradient backgrounds
- **Smooth Animations** and hover effects
- **Responsive Layout** for all devices
- **Professional Color Scheme**
- **Intuitive Navigation** with breadcrumbs and quick actions

## 🗄️ Database Schema

### Core Models
- **User**: Authentication, profile, preferences
- **Team**: Team information and settings
- **TeamMember**: User-team relationships with roles
- **Task**: Comprehensive task data with progress tracking
- **TaskComment**: Task discussion threads
- **TaskAttachment**: File upload support
- **Notification**: In-app notification system
- **ActivityLog**: User action tracking for audit trails

## 🛠️ Development

### Database Initialization
The SQLite database is automatically created on first run. To reset:
```bash
# Stop the application
# Delete the database file
rm instance/todo_teams.db  # Linux/macOS
del instance\todo_teams.db  # Windows
# Restart the application
python app.py
```

### Adding New Features
1. **Models**: Add new models to `app.py`
2. **Routes**: Add new routes with proper decorators
3. **Templates**: Create corresponding HTML templates
4. **Styling**: Update CSS in `base.html`

### Code Structure Guidelines
- **Route Functions**: Use descriptive names and include docstrings
- **Template Organization**: Extend `base.html` for consistency
- **Error Handling**: Use flash messages for user feedback
- **Security**: Always use `@login_required` for protected routes

## 🚀 Production Deployment

### Environment Variables
Create a `.env` file for production:
```env
SECRET_KEY=your-super-secret-production-key
DATABASE_URL=your-production-database-url
FLASK_ENV=production
```

### Database Migration
For production databases (PostgreSQL/MySQL), see the comprehensive guide in `DATABASE_MIGRATION_GUIDE.md`

### Deployment Platforms
- **Heroku**: Use provided `Procfile` equivalent
- **Railway**: Direct deployment support
- **DigitalOcean**: App Platform compatible
- **AWS/Azure**: Container deployment ready

## 🔧 Configuration

### Flask Configuration
```python
# Development
app.config['DEBUG'] = True
app.config['SECRET_KEY'] = 'development-key'

# Production
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL')
```

### Database Options
- **SQLite**: Default for development
- **PostgreSQL**: Recommended for production
- **MySQL**: Alternative production option

## 🧪 Testing

### Manual Testing Checklist
- [ ] User registration and login
- [ ] Team creation and member management
- [ ] Task creation with team member assignment
- [ ] Task progress updates and completion
- [ ] Comment system functionality
- [ ] Notification generation and display
- [ ] Search and filtering features
- [ ] Profile editing and preferences
- [ ] Analytics dashboard data accuracy

### Demo Data Creation
1. Register multiple users
2. Create teams and add members
3. Create tasks with various priorities and due dates
4. Add comments and update progress
5. Test all notification triggers

## 🐛 Troubleshooting

### Common Issues

**Database Column Errors**
```
Error: no such column: task.estimated_hours
```
Solution: Delete `instance/todo_teams.db` and restart the app

**Import Errors**
```
ModuleNotFoundError: No module named 'flask'
```
Solution: Activate virtual environment and install requirements

**Port Already in Use**
```
Address already in use
```
Solution: Kill existing Python processes or change port in `app.py`

**Template Not Found**
```
TemplateNotFound: dashboard.html
```
Solution: Ensure all templates are in the `templates/` directory

## 📈 Performance Optimization

### Database Optimization
- Add indexes for frequently queried columns
- Use database connection pooling for production
- Implement query pagination for large datasets

### Frontend Optimization
- Minimize CSS and JavaScript
- Implement lazy loading for images
- Use CDN for static assets

### Caching
- Implement Redis for session storage
- Cache frequently accessed data
- Use browser caching for static assets

## 🔒 Security Best Practices

### Implementation
- ✅ Password hashing with Werkzeug
- ✅ Session management
- ✅ CSRF protection via Flask-WTF (recommended addition)
- ✅ SQL injection prevention via SQLAlchemy ORM
- ✅ XSS prevention via template escaping

### Recommendations
- Enable HTTPS in production
- Implement rate limiting
- Add input validation
- Regular security updates
- Environment variable usage for secrets

## 📚 API Documentation

### Core Endpoints
- `GET /` - Redirect to dashboard or login
- `POST /register` - User registration
- `POST /login` - User authentication
- `GET /dashboard` - Main dashboard with filters
- `GET /profile` - User profile display
- `POST /profile/edit` - Profile updates
- `GET /notifications` - Notification center
- `GET /analytics` - Analytics dashboard
- `GET /api/team/<id>/members` - AJAX team members

### Response Formats
- **HTML**: Standard page responses
- **JSON**: AJAX endpoints return JSON
- **Redirects**: Post-processing redirects with flash messages

## 🤝 Contributing

### Development Workflow
1. Fork the repository
2. Create a feature branch
3. Make changes with proper testing
4. Submit a pull request with description

### Code Standards
- Follow PEP 8 for Python code
- Use meaningful variable names
- Add comments for complex logic
- Update documentation for new features

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🎯 Future Enhancements

### Planned Features
- [ ] Real-time chat integration
- [ ] File upload and attachment system
- [ ] Email notification system
- [ ] Mobile app development
- [ ] API for third-party integrations
- [ ] Advanced reporting and exports
- [ ] Calendar integration
- [ ] Automated testing suite

### Technical Improvements
- [ ] Database migrations with Flask-Migrate
- [ ] API versioning
- [ ] Docker containerization
- [ ] CI/CD pipeline setup
- [ ] Performance monitoring
- [ ] Error tracking integration

---

## 🆘 Support

For issues, questions, or contributions:
1. Check the troubleshooting section
2. Search existing issues
3. Create a new issue with detailed description
4. Include error messages and system information

**Happy Task Managing!** 🎉✨