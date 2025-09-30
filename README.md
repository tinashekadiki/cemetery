# Cemetery Management System

A comprehensive Django-based web application for managing cemetery records, tracking deceased persons, logging activities, and analyzing search patterns.

## 📋 Table of Contents

- [Features](#features)
- [Requirements](#requirements)
- [Installation](#installation)
- [Configuration](#configuration)
- [Running the Application](#running-the-application)
- [Usage Guide](#usage-guide)
- [Database Models](#database-models)
- [User Roles & Permissions](#user-roles--permissions)
- [CSV Upload Format](#csv-upload-format)
- [API Endpoints](#api-endpoints)
- [Troubleshooting](#troubleshooting)

## ✨ Features

- **Dashboard**: Overview of total deceased records, activities, and recent searches
- **Bulk CSV Upload**: Import multiple deceased records at once
- **Advanced Search**: Search deceased persons by name with pagination (10 results per page)
- **Activity Logging**: Track tombstone installations and renewals
- **Analytics Dashboard**: Visualize top 10 search queries with interactive charts
- **Search Log Export**: Download complete search history as CSV
- **User Authentication**: Secure login/logout system with permission-based access
- **Responsive UI**: Bootstrap 5.3.2 powered interface with sidebar navigation

## 🔧 Requirements

- Python 3.8+ (tested with Python 3.13.5)
- Django 5.2.3
- SQLite3 (included with Python)

## 📦 Installation

### 1. Clone or Navigate to the Project

```bash
cd cemetery_system
```

### 2. Create Virtual Environment

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

### 3. Install Django

```bash
pip install django==5.2.3
```

### 4. Apply Database Migrations

```bash
python manage.py migrate
```

### 5. Create Superuser (Admin Account)

```bash
python manage.py createsuperuser
```

You'll be prompted to enter:
- Username
- Email address (optional)
- Password (enter twice)

**Important**: Save these credentials - you'll need them to access admin features!

## ⚙️ Configuration

### Current Settings (cemetery_system/settings.py)

- **Database**: SQLite3 (`db.sqlite3`)
- **Debug Mode**: Enabled (DEBUG = True)
- **Time Zone**: UTC
- **Login Redirects**:
  - After login → `/dashboard/`
  - After logout → `/login/`

### ⚠️ Security Notes

**Before deploying to production:**

1. Change `SECRET_KEY` in `settings.py`
2. Set `DEBUG = False`
3. Configure `ALLOWED_HOSTS`
4. Switch to PostgreSQL/MySQL for production database
5. Set up proper static file serving
6. Configure environment variables for sensitive data

## 🚀 Running the Application

### Start Development Server

```bash
python manage.py runserver
```

The application will be available at: **http://127.0.0.1:8000/**

### Default Access Points

- **Dashboard**: http://127.0.0.1:8000/dashboard/
- **Login**: http://127.0.0.1:8000/login/
- **Admin Panel**: http://127.0.0.1:8000/admin/

## 📖 Usage Guide

### Initial Setup After Installation

1. **Access Admin Panel** (http://127.0.0.1:8000/admin/)
   - Login with your superuser credentials
   - Create additional users if needed

2. **Assign Permissions** (for non-superuser accounts)
   - Go to Admin → Users → Select user
   - Permissions needed:
     - `records | deceased | Can add deceased` - for CSV upload
     - `records | search log | Can view search log` - for analytics

### Using the Application

#### 1. Dashboard
- View total deceased records count
- View total activities logged
- See last 5 searches with timestamps

#### 2. Upload CSV Records
- **Access**: Click "Upload CSV" in sidebar (requires login + permission)
- **Format**: See [CSV Upload Format](#csv-upload-format) below
- **Process**: Select file → Click "Upload CSV" → Success message displays

#### 3. Search Records
- **Access**: Click "Search Records" in sidebar
- Enter name (partial matches work)
- Results show 10 per page with pagination
- All searches are automatically logged for analytics

#### 4. Log Activity
- **Access**: Click "Log Activity" in sidebar
- Enter:
  - Deceased ID (get this from search results or admin)
  - Activity Type (Tombstone Installation or Renewal)
  - Activity Date
- Click "Log Activity"

#### 5. View Analytics
- **Access**: Click "Analytics" in sidebar (requires login + permission)
- View bar chart of top 10 search queries from current year
- See table with query counts

#### 6. Export Search Logs
- **URL**: http://127.0.0.1:8000/export-logs/
- Downloads CSV file: `search_logs.csv`
- Contains: Query, Result Count, Timestamp

## 🗃️ Database Models

### Graveyard
- `name`: Cemetery name (max 100 chars)
- `number`: Cemetery identification number (max 20 chars)

### Deceased
- `name`: Full name of deceased (max 100 chars)
- `cause_of_death`: Text description
- `date_of_death`: Date field
- `graveyard`: Foreign key to Graveyard

### Activity
- `deceased`: Foreign key to Deceased
- `activity_type`: Choice field ('tombstone_installation' or 'renewal')
- `activity_date`: Date of activity

### SearchLog
- `query`: Search term used (max 100 chars)
- `result_count`: Number of results found
- `timestamp`: Auto-generated on creation

## 👥 User Roles & Permissions

### Superuser
- Full access to all features
- Can access Django admin panel
- Can create/modify users and permissions

### Staff User with Permissions
- `records.add_deceased`: Can upload CSV files
- `records.view_searchlog`: Can view analytics dashboard

### Regular User (No Special Permissions)
- Can view dashboard
- Can search records
- Can log activities
- Cannot upload CSV
- Cannot view analytics

## 📄 CSV Upload Format

Your CSV file must have these **exact column names**:

```csv
graveyard_name,graveyard_number,name,cause_of_death,date_of_death
Warren Hills Cemetery,GY-001,John Doe,Natural Causes,2024-01-15
Warren Hills Cemetery,GY-001,Jane Smith,Heart Disease,2024-02-20
Sunset Memorial,GY-002,Robert Johnson,Old Age,2024-03-10
```

### Column Requirements:
- `graveyard_name`: Name of the cemetery
- `graveyard_number`: Cemetery ID code
- `name`: Full name of deceased person
- `cause_of_death`: Reason for death
- `date_of_death`: Format YYYY-MM-DD

### Notes:
- Graveyards are created automatically if they don't exist
- Duplicate graveyard names with same number won't create duplicates
- All fields are required

## 🔗 API Endpoints

| URL | View | Method | Auth Required | Permission Required |
|-----|------|--------|---------------|---------------------|
| `/dashboard/` | Dashboard | GET | No | None |
| `/upload/` | Upload CSV | GET/POST | Yes | `records.add_deceased` |
| `/search/` | Search Records | GET | No | None |
| `/activity/` | Log Activity | GET/POST | No | None |
| `/analytics/` | Analytics View | GET | Yes | `records.view_searchlog` |
| `/export-logs/` | Export Logs | GET | No | None |
| `/login/` | Login | GET/POST | No | None |
| `/logout/` | Logout | GET | No | None |
| `/admin/` | Admin Panel | GET/POST | Yes | Staff Status |

## 🧪 Testing

### Run All Tests
```bash
python manage.py test
```

### Run Specific App Tests
```bash
python manage.py test records
```

### Run Specific Test
```bash
python manage.py test records.tests.TestClassName.test_method_name
```

## 🐛 Troubleshooting

### Django Not Found Error
```
ModuleNotFoundError: No module named 'django'
```
**Solution**: Activate virtual environment and install Django
```bash
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install django==5.2.3
```

### Migration Errors
```
python manage.py migrate
```
If you get errors, try:
```bash
python manage.py makemigrations records
python manage.py migrate
```

### Permission Denied on Upload/Analytics
**Solution**: Login with superuser OR assign proper permissions via admin panel

### CSV Upload Fails
**Checklist**:
- Is user logged in?
- Does user have `add_deceased` permission?
- Is CSV format correct (see [CSV Upload Format](#csv-upload-format))?
- Are date fields in YYYY-MM-DD format?

### Static Files Not Loading
In development, Django serves static files automatically. If Bootstrap doesn't load:
- Check internet connection (CDN links in base.html)
- Clear browser cache

## 🔧 Useful Management Commands

```bash
# Create new migrations after model changes
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Create admin user
python manage.py createsuperuser

# Open Django shell for debugging
python manage.py shell

# Check for problems
python manage.py check

# Collect static files (for production)
python manage.py collectstatic
```

## 📊 Database Access

### SQLite Database Location
`db.sqlite3` in project root

### View Data Directly
```bash
# Open SQLite shell
sqlite3 db.sqlite3

# View tables
.tables

# View deceased records
SELECT * FROM records_deceased;

# Exit
.quit
```

## 🔐 Security Checklist for Production

- [ ] Change SECRET_KEY to random value
- [ ] Set DEBUG = False
- [ ] Configure ALLOWED_HOSTS
- [ ] Use PostgreSQL/MySQL instead of SQLite
- [ ] Set up HTTPS
- [ ] Configure proper CORS settings
- [ ] Use environment variables for sensitive data
- [ ] Set up proper logging
- [ ] Configure email backend for password resets
- [ ] Enable CSRF protection (already enabled)
- [ ] Set up regular database backups

## 📝 Notes

- Search is case-insensitive and matches partial names
- All searches are automatically logged (cannot be disabled)
- Analytics only shows data from current year
- Pagination shows 10 results per page (configurable in views.py:50)
- Time zone is UTC (configurable in settings.py:108)

## 🎯 Quick Start Checklist

- [ ] Create virtual environment
- [ ] Install Django 5.2.3
- [ ] Run migrations (`python manage.py migrate`)
- [ ] Create superuser (`python manage.py createsuperuser`)
- [ ] Start server (`python manage.py runserver`)
- [ ] Login at http://127.0.0.1:8000/login/
- [ ] Upload sample CSV or manually add data via admin
- [ ] Test all features

---

**Need Help?** Check Django documentation at https://docs.djangoproject.com/en/5.2/