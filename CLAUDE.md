# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Django 5.2.3 cemetery management system that tracks deceased persons, graveyards, activities, and provides search functionality with analytics.

## Development Commands

### Running the Development Server
```bash
python manage.py runserver
```

### Database Management
```bash
# Create migrations after model changes
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Create superuser for admin access
python manage.py createsuperuser
```

### Testing
```bash
# Run all tests
python manage.py test

# Run tests for specific app
python manage.py test records

# Run specific test
python manage.py test records.tests.TestClassName.test_method_name
```

### Admin and Shell Access
```bash
# Access Django admin at http://localhost:8000/admin/
# Access Django shell for debugging
python manage.py shell
```

## Architecture

### Core Models (records/models.py)

- **Graveyard**: Stores cemetery information (name, number)
- **Deceased**: Main model tracking deceased persons with name, cause_of_death, date_of_death, and foreign key to Graveyard
- **Activity**: Tracks activities (tombstone installation, renewals) for deceased persons
- **SearchLog**: Automatically logs all searches with query, result count, and timestamp

### URL Structure

- `/dashboard/` - Main dashboard showing statistics
- `/upload/` - CSV bulk upload (requires login + add_deceased permission)
- `/search/` - Search deceased by name (paginated, logs queries)
- `/activity/` - Log activities for deceased
- `/analytics/` - View search analytics (requires login + view_searchlog permission)
- `/export-logs/` - Export search logs as CSV
- `/login/`, `/logout/` - Authentication endpoints

### Authentication & Permissions

- Uses Django's built-in authentication system
- Upload CSV requires: `@login_required` and `@permission_required('records.add_deceased')`
- Analytics requires: `@login_required` and `@permission_required('records.view_searchlog')`
- Login redirects to `/dashboard/`, logout redirects to `/login/` (configured in settings.py:125-126)

### Database

SQLite3 database (`db.sqlite3`) - not suitable for production at scale

### CSV Upload Format

The upload_csv view expects CSV with columns: `graveyard_name`, `graveyard_number`, `name`, `cause_of_death`, `date_of_death`

### Search Functionality

Search is case-insensitive partial match on deceased name (`name__icontains`). All searches are logged to SearchLog model for analytics.

## Key Implementation Details

- Templates located in `records/templates/records/` and `records/templates/registration/`
- No custom admin configuration yet (records/admin.py is empty)
- Search results paginated at 10 items per page (views.py:50)
- Analytics shows top 10 queries from current year (views.py:73)