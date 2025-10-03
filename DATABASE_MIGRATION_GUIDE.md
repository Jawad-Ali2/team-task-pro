# Database Migration Guide: From SQLite to Online Database

This guide will help you migrate your TeamTask Pro application from the local SQLite database to an online database (PostgreSQL or MySQL).

## Option 1: PostgreSQL (Recommended for Production)

### 1. Install Required Dependencies

Add to your `requirements.txt`:
```txt
psycopg2-binary==2.9.7
python-decouple==3.8
```

### 2. Update Configuration

Create a `.env` file in your project root:
```env
# Database Configuration
DATABASE_URL=postgresql://username:password@host:port/database_name

# For development
# DATABASE_URL=postgresql://user:pass@localhost:5432/teamtask_pro

# For production (example with Railway, Heroku, etc.)
# DATABASE_URL=postgresql://postgres:password@containers-us-west-xxx.railway.app:5432/railway

# Secret Key (generate a new one for production!)
SECRET_KEY=your-super-secret-key-here-change-this-in-production
```

### 3. Update app.py Configuration

Replace the database configuration section in `app.py`:

```python
from decouple import config
import os

# Configuration
app.config['SECRET_KEY'] = config('SECRET_KEY', default='your-secret-key-change-this')

# Database Configuration
DATABASE_URL = config('DATABASE_URL', default='sqlite:///todo_teams.db')
if DATABASE_URL.startswith('postgres://'):
    DATABASE_URL = DATABASE_URL.replace('postgres://', 'postgresql://', 1)

app.config['SQLALCHEMY_DATABASE_URI'] = DATABASE_URL
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
```

### 4. Migration Script

Create `migrate_to_postgresql.py`:

```python
import sqlite3
import psycopg2
from psycopg2.extras import RealDictCursor
from decouple import config
import sys

def migrate_sqlite_to_postgresql():
    # SQLite connection
    sqlite_conn = sqlite3.connect('instance/todo_teams.db')
    sqlite_conn.row_factory = sqlite3.Row
    sqlite_cursor = sqlite_conn.cursor()
    
    # PostgreSQL connection
    pg_conn = psycopg2.connect(config('DATABASE_URL'))
    pg_cursor = pg_conn.cursor()
    
    try:
        # Get all table names from SQLite
        sqlite_cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = [row[0] for row in sqlite_cursor.fetchall()]
        
        for table in tables:
            if table == 'sqlite_sequence':
                continue
                
            print(f"Migrating table: {table}")
            
            # Get data from SQLite
            sqlite_cursor.execute(f"SELECT * FROM {table}")
            rows = sqlite_cursor.fetchall()
            
            if not rows:
                print(f"  No data in {table}")
                continue
                
            # Get column names
            columns = [description[0] for description in sqlite_cursor.description]
            
            # Clear existing data in PostgreSQL
            pg_cursor.execute(f"TRUNCATE TABLE {table} RESTART IDENTITY CASCADE;")
            
            # Insert data into PostgreSQL
            placeholders = ','.join(['%s'] * len(columns))
            query = f"INSERT INTO {table} ({','.join(columns)}) VALUES ({placeholders})"
            
            for row in rows:
                pg_cursor.execute(query, tuple(row))
            
            print(f"  Migrated {len(rows)} rows")
        
        pg_conn.commit()
        print("Migration completed successfully!")
        
    except Exception as e:
        pg_conn.rollback()
        print(f"Migration failed: {e}")
        sys.exit(1)
    
    finally:
        sqlite_conn.close()
        pg_conn.close()

if __name__ == "__main__":
    migrate_sqlite_to_postgresql()
```

## Option 2: MySQL

### 1. Install Required Dependencies

Add to your `requirements.txt`:
```txt
PyMySQL==1.1.0
python-decouple==3.8
```

### 2. Update Configuration

Create a `.env` file:
```env
# MySQL Database Configuration
DATABASE_URL=mysql+pymysql://username:password@host:port/database_name

# Example for local MySQL
# DATABASE_URL=mysql+pymysql://root:password@localhost:3306/teamtask_pro

# Example for cloud MySQL (PlanetScale, AWS RDS, etc.)
# DATABASE_URL=mysql+pymysql://user:pass@aws-rds-endpoint:3306/teamtask_pro

SECRET_KEY=your-super-secret-key-here
```

### 3. Update app.py for MySQL

```python
from decouple import config

app.config['SECRET_KEY'] = config('SECRET_KEY', default='your-secret-key-change-this')
app.config['SQLALCHEMY_DATABASE_URI'] = config('DATABASE_URL', default='sqlite:///todo_teams.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# MySQL specific configuration
if 'mysql' in app.config['SQLALCHEMY_DATABASE_URI']:
    app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
        'pool_pre_ping': True,
        'pool_recycle': 300,
    }
```

## Option 3: Cloud Database Services

### Railway (PostgreSQL)
1. Sign up at [railway.app](https://railway.app)
2. Create a new project
3. Add PostgreSQL service
4. Copy the connection string from Railway dashboard
5. Set in your `.env` file

### Supabase (PostgreSQL)
1. Sign up at [supabase.com](https://supabase.com)
2. Create a new project
3. Go to Settings > Database
4. Copy the connection string
5. Set in your `.env` file

### PlanetScale (MySQL)
1. Sign up at [planetscale.com](https://planetscale.com)
2. Create a new database
3. Create a branch (main)
4. Copy connection string
5. Set in your `.env` file

## Deployment Steps

### 1. Prepare for Production

Update `app.py` for production:

```python
import os
from decouple import config

# Production configuration
class Config:
    SECRET_KEY = config('SECRET_KEY')
    SQLALCHEMY_DATABASE_URI = config('DATABASE_URL')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Production optimizations
    if 'postgresql' in SQLALCHEMY_DATABASE_URI:
        SQLALCHEMY_ENGINE_OPTIONS = {
            'pool_size': 10,
            'pool_recycle': 120,
            'pool_pre_ping': True
        }

app.config.from_object(Config)
```

### 2. Create Procfile (for Heroku/Railway)

```
web: python app.py
release: python -c "from app import db; db.create_all()"
```

### 3. Update requirements.txt

```txt
Flask==2.3.3
Flask-SQLAlchemy==3.0.5
Werkzeug==2.3.7
psycopg2-binary==2.9.7
python-decouple==3.8
gunicorn==21.2.0
```

### 4. Environment Variables for Production

Set these environment variables in your hosting platform:

```
SECRET_KEY=your-production-secret-key
DATABASE_URL=your-production-database-url
FLASK_ENV=production
```

## Migration Commands

### Initialize new database:
```bash
python -c "from app import db; db.create_all()"
```

### Migrate existing SQLite data:
```bash
python migrate_to_postgresql.py
```

### Verify migration:
```bash
python -c "from app import *; print(f'Users: {User.query.count()}, Teams: {Team.query.count()}, Tasks: {Task.query.count()}')"
```

## Troubleshooting

### Common Issues:

1. **Connection refused**: Check if database server is running and credentials are correct
2. **SSL errors**: Add `?sslmode=require` to PostgreSQL URL or `?ssl=true` to MySQL URL
3. **Character encoding**: Ensure database uses UTF-8 encoding
4. **Timeout errors**: Increase connection timeout in database URL

### Testing Connection:

```python
from sqlalchemy import create_engine
from decouple import config

engine = create_engine(config('DATABASE_URL'))
try:
    connection = engine.connect()
    print("Database connection successful!")
    connection.close()
except Exception as e:
    print(f"Connection failed: {e}")
```

## Security Considerations

1. **Never commit .env files** - Add `.env` to `.gitignore`
2. **Use strong passwords** for database users
3. **Enable SSL/TLS** for database connections
4. **Regularly update dependencies**
5. **Use environment variables** for all sensitive configuration
6. **Backup your database** regularly

## Performance Tips

1. **Index frequently queried columns**
2. **Use connection pooling** in production
3. **Monitor query performance**
4. **Consider read replicas** for high-traffic applications
5. **Use database-specific optimizations**

This migration will significantly improve your app's scalability and make it production-ready! 🚀