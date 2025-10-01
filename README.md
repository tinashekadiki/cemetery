# Cemetery Management System

A comprehensive Django-based web application for managing cemetery operations including graveyards, grave stands, deceased records, informants, financial transactions, and analytics. Built with Django 5.2.3 and modern responsive UI.

## 📋 Table of Contents

- [Features](#features)
- [System Architecture](#system-architecture)
- [Requirements](#requirements)
- [Installation](#installation)
- [Configuration](#configuration)
- [Running the Application](#running-the-application)
- [Usage Guide](#usage-guide)
- [Database Models](#database-models)
- [User Roles & Permissions](#user-roles--permissions)
- [CSV Upload Format](#csv-upload-format)
- [Financial Management](#financial-management)
- [API Endpoints](#api-endpoints)
- [Testing](#testing)
- [Troubleshooting](#troubleshooting)
- [Production Deployment](#production-deployment)

## ✨ Features

### Cemetery Management
- **Graveyard Management**: Create and manage multiple cemeteries with location tracking
- **Grave Stand Management**: Track individual grave plots with status (available, reserved, occupied)
- **Auto-Generation**: Automatically generate multiple grave stands with sequential numbering
- **Capacity Tracking**: Real-time utilization percentages and availability statistics

### Records & Documentation
- **Deceased Records**: Comprehensive tracking with personal information, burial dates, and grave assignments
- **Informant Management**: Store and manage informant (next of kin) contact details
- **Bulk CSV Upload**: Import multiple deceased records at once
- **Advanced Search**: Search deceased persons by name with pagination and automatic logging
- **Activity Logging**: Track tombstone installations and renewals

### Financial Management
- **Quotation System**: Generate quotes for grave stands with automatic price population
- **Invoice Management**: Create and track invoices linked to quotes or standalone
- **Transaction Processing**: Record payments with multiple payment methods (cash, card, bank transfer, mobile money, cheque)
- **Financial Reporting**: Track revenue, pending payments, and overdue invoices
- **Automatic Status Updates**: Invoices automatically marked as paid when fully settled

### Analytics & Reporting
- **Interactive Dashboard**: Real-time statistics for graves, deceased, and financial metrics
- **Search Analytics**: Visualize top 10 search queries with interactive charts
- **Financial Analytics**: Revenue tracking, payment status monitoring
- **Deaths by Month**: Trend analysis with chart visualization
- **Export Capabilities**: CSV export for search logs and financial reports

### User Management & Security
- **Role-Based Access Control**: Fine-grained permissions for different user types
- **User Registration**: Self-registration with admin approval workflow
- **Staff Management**: Admin interface for creating and managing users
- **Secure Authentication**: Django's built-in authentication system with session management
- **Permission Groups**: Organize permissions by role (Admin, Manager, Staff, Viewer)

### User Interface
- **Responsive Design**: Bootstrap 5.3.2 powered interface works on all devices
- **Professional Landing Page**: Public-facing homepage with feature showcase
- **Sidebar Navigation**: Organized menu with collapsible sections
- **Enhanced Dashboard**: Modern cards, charts, and statistics
- **Form Validation**: Client-side and server-side validation with helpful error messages
- **Real-time Updates**: JavaScript-powered auto-population for related fields

## 🏗️ System Architecture

### Technology Stack
- **Backend**: Django 5.2.3 (Python web framework)
- **Database**: SQLite3 (development), PostgreSQL/MySQL recommended for production
- **Frontend**: HTML5, CSS3, JavaScript (ES6+)
- **UI Framework**: Bootstrap 5.3.2
- **Icons**: Bootstrap Icons
- **Charts**: Chart.js for data visualization

### Project Structure
```
cemetery_system/
├── cemetery_system/          # Project settings
│   ├── settings.py          # Django configuration
│   ├── urls.py              # URL routing
│   └── wsgi.py              # WSGI entry point
├── records/                  # Main application
│   ├── models.py            # Database models
│   ├── views.py             # View logic
│   ├── forms.py             # Form definitions
│   ├── urls.py              # App URL patterns
│   ├── templates/           # HTML templates
│   │   ├── records/         # App-specific templates
│   │   └── registration/    # Auth templates
│   ├── migrations/          # Database migrations
│   └── tests.py             # Test suite
├── static/                   # Static files (CSS, JS, images)
├── db.sqlite3               # SQLite database (development)
├── manage.py                # Django management script
├── CLAUDE.md               # AI assistant instructions
└── README.md               # This file
```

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
   - Common permission sets:
     - **Cemetery Manager**: add/change/view/delete permissions for graveyards, grave stands, deceased, informants
     - **Financial Staff**: add/change/view permissions for quotes, invoices, transactions
     - **Viewer**: view-only permissions for all models
     - **Admin**: all permissions (or make user staff with is_superuser)

### Using the Application

#### 1. Enhanced Dashboard
Access: http://127.0.0.1:8000/dashboard/ or http://127.0.0.1:8000/enhanced-dashboard/

**Features**:
- **Grave Statistics**: Total graves, available, occupied, reserved counts
- **Deceased Statistics**: Total deceased, this month, this year counts
- **Financial Overview**: Total invoices, revenue collected, pending and overdue amounts
- **Deaths by Month Chart**: Visual trend analysis for last 12 months
- **Recent Deceased**: Quick access to latest records
- **Recent Transactions**: Latest payment activities
- **Recent Searches**: Last 5 search queries with results

#### 2. Graveyard Management

**Create Graveyard**:
- Navigate to Graveyards → Add Graveyard
- Fill in graveyard information:
  - Name (e.g., "Warren Hills Cemetery")
  - Number (unique identifier, e.g., "WHC-001")
  - Location (optional physical address)
- Auto-generate grave stands (optional):
  - Number of Stands: How many to generate (e.g., 100)
  - Section Prefix: Section identifier (e.g., "A", "B", "Section-A")
  - Default Size: Single, Double, Family, or Child
  - Default Price: Price per grave stand
- Example: 100 stands with prefix "A" creates A-001, A-002... A-100

**View Graveyards**:
- Browse list of all cemeteries
- See utilization percentages and capacity
- Filter/search by name or number
- Click "View" to see details and grave stands

#### 3. Grave Stand Management

**Individual Creation**:
- Navigate to Grave Stands → Add Stand
- Enter stand number, section, size, status, price
- Link to graveyard

**Bulk Operations**:
- Use graveyard auto-generation feature
- Stands created with sequential numbering
- Default status: Available

**Status Management**:
- **Available**: Ready for assignment
- **Reserved**: Held for future use
- **Occupied**: Assigned to deceased (auto-updated when deceased assigned)

#### 4. Informant Management

**Create Informant**:
- Navigate to Informants → Add Informant
- Required fields:
  - Name
  - Contact (phone or email)
  - Relation to deceased
- Optional fields:
  - ID number
  - Physical address

**Use Cases**:
- Link to deceased records as next of kin
- Generate quotes for grave purchases
- Invoice billing contacts

#### 5. Deceased Records Management

**Add Deceased**:
- Navigate to Deceased → Add Deceased
- Fill in personal information:
  - Name, date of birth, date of death
  - ID number (national ID or passport)
  - Cause of death
- Select graveyard
- Assign grave stand (shows only available stands)
- Link informant (next of kin)
- Set burial date

**Grave Assignment**:
- Option 1: Assign during deceased creation
- Option 2: Use "Assign Grave" workflow
  - Select deceased without grave assignment
  - Choose available grave stand
  - System automatically updates stand status to "Occupied"

**Search & View**:
- Search by name (partial matches supported)
- View detailed deceased information
- See linked grave stand and location
- Access related informant details

#### 6. Bulk CSV Upload

**Access**: Navigate to Bulk Upload (requires `add_deceased` permission)

**Process**:
1. Prepare CSV file with correct format (see [CSV Upload Format](#csv-upload-format))
2. Click "Choose File" and select your CSV
3. Click "Upload"
4. System validates and imports records
5. Success message shows number of records imported

**Features**:
- Auto-creates graveyards if they don't exist
- Validates all fields before import
- Shows detailed error messages for invalid data
- Supports Excel (.xlsx, .xls) and CSV formats

#### 7. Financial Management

**Create Quote**:
- Navigate to Quotes → Create Quote
- Select informant (client)
- Choose grave stand (price auto-populates)
- Add additional fees if needed
- Set validity period (defaults to 30 days)
- Status defaults to "Pending"

**Quote Workflow**:
1. Create quote with "Pending" status
2. Update status to "Accepted" once client approves
3. Convert accepted quote to invoice
4. Track invoice and payments

**Create Invoice**:
- Option 1: Convert from accepted quote
- Option 2: Create standalone invoice
- Link to quote (optional), informant, and deceased
- Set amounts, fees, tax
- Set due date
- Track status: Pending, Paid, Overdue, Cancelled

**Record Transaction**:
- Navigate to Transactions → Add Transaction
- Select invoice
- Enter payment amount
- Choose payment method:
  - Cash
  - Card
  - Bank Transfer
  - Mobile Money
  - Cheque
- Add reference number
- System automatically updates invoice status when paid

**Financial Reports**:
- Navigate to Financial Report
- View revenue by period
- Filter by date range, status, payment method
- Export reports as CSV

#### 8. Search & Analytics

**Search Records**:
- Navigate to Search
- Enter name (case-insensitive, partial matches)
- Results paginated (10 per page)
- All searches automatically logged

**View Analytics**:
- Navigate to Analytics (requires `view_searchlog` permission)
- View top 10 search queries from current year
- Interactive bar chart visualization
- Export search logs as CSV

#### 9. User Management (Admin Only)

**Create Users**:
- Navigate to Users → Create User
- Set username, password, email
- Assign permissions and groups
- Set account status (active/inactive)

**Manage Permissions**:
- Edit user → Permissions tab
- Assign individual permissions or groups
- Staff status required for admin panel access
- Superuser status grants all permissions

## 🗃️ Database Models

### Graveyard
Represents a cemetery or burial ground location.

**Fields**:
- `name`: Cemetery name (CharField, max 100 chars)
- `number`: Unique cemetery identification number (CharField, max 20 chars)
- `location`: Physical address or description (TextField, optional)
- `total_capacity`: Total number of grave stands (IntegerField, auto-calculated)
- `created_at`: Creation timestamp (DateTimeField)
- `updated_at`: Last update timestamp (DateTimeField)

**Methods**:
- `get_occupied_count()`: Returns count of occupied stands
- `get_available_count()`: Returns count of available stands
- `get_reserved_count()`: Returns count of reserved stands
- `get_utilization_percentage()`: Calculates occupancy percentage

**Relationships**:
- One-to-Many with GraveStand (related_name: `grave_stands`)

### GraveStand
Represents individual grave plots within a graveyard.

**Fields**:
- `stand_number`: Unique identifier (CharField, max 50 chars, unique)
- `section`: Section name/identifier (CharField, max 100 chars)
- `size`: Grave size (CharField, max 50 chars) - e.g., Single, Double, Family, Child
- `status`: Availability status (CharField, choices: available/reserved/occupied)
- `price`: Price for this stand (DecimalField, 10 digits, 2 decimal places)
- `graveyard`: Foreign key to Graveyard
- `created_at`: Creation timestamp (DateTimeField)
- `updated_at`: Last update timestamp (DateTimeField)

**Relationships**:
- Many-to-One with Graveyard
- One-to-One with Deceased (related_name: `deceased_person`)

### Informant
Stores information about next of kin or informants.

**Fields**:
- `name`: Full name (CharField, max 200 chars)
- `contact`: Phone or email (CharField, max 100 chars)
- `relation`: Relationship to deceased (CharField, max 100 chars)
- `id_number`: National ID or other identifier (CharField, max 50 chars, optional)
- `address`: Physical address (TextField, optional)
- `created_at`: Creation timestamp (DateTimeField)

**Relationships**:
- One-to-Many with Deceased (related_name: `deceased_persons`)
- One-to-Many with Quote (related_name: `quotes`)
- One-to-Many with Invoice (related_name: `invoices`)

### Deceased
Comprehensive record of deceased persons.

**Fields**:
- `name`: Full name (CharField, max 100 chars)
- `date_of_birth`: Birth date (DateField, optional)
- `date_of_death`: Death date (DateField, required)
- `id_number`: National ID or passport (CharField, max 50 chars, unique)
- `cause_of_death`: Description of cause (TextField)
- `graveyard`: Foreign key to Graveyard
- `grave_stand`: One-to-one to GraveStand (optional, auto-updates stand status)
- `informant`: Foreign key to Informant (optional)
- `burial_date`: Date of burial (DateField, optional)
- `created_at`: Creation timestamp (DateTimeField)
- `updated_at`: Last update timestamp (DateTimeField)

**Behaviors**:
- When grave_stand is assigned, automatically updates stand status to "occupied"

**Relationships**:
- Many-to-One with Graveyard
- One-to-One with GraveStand
- Many-to-One with Informant
- One-to-Many with Activity
- One-to-Many with Invoice (related_name: `invoices`)

### Activity
Tracks activities related to deceased persons.

**Fields**:
- `deceased`: Foreign key to Deceased
- `activity_type`: Type of activity (CharField, choices: tombstone_installation/renewal)
- `activity_date`: Date activity occurred (DateField)

**Relationships**:
- Many-to-One with Deceased

### Quote
Financial quotations for grave purchases.

**Fields**:
- `quote_number`: Unique identifier (CharField, auto-generated as QT-YYYYMMDDHHMMSS)
- `informant`: Foreign key to Informant (client)
- `grave_stand`: Foreign key to GraveStand
- `amount`: Base amount (DecimalField, from grave stand price)
- `additional_fees`: Extra charges (DecimalField, default 0)
- `notes`: Additional information (TextField, optional)
- `status`: Quote status (CharField, choices: pending/accepted/rejected/expired)
- `valid_until`: Expiration date (DateField)
- `created_by`: Foreign key to User (who created the quote)
- `created_at`: Creation timestamp (DateTimeField)
- `updated_at`: Last update timestamp (DateTimeField)

**Properties**:
- `total_amount`: Returns amount + additional_fees

**Relationships**:
- Many-to-One with Informant
- Many-to-One with GraveStand
- Many-to-One with User
- One-to-One with Invoice (related_name: `invoice`)

### Invoice
Financial invoices for cemetery services.

**Fields**:
- `invoice_number`: Unique identifier (CharField, auto-generated as INV-YYYYMMDDHHMMSS)
- `quote`: One-to-one to Quote (optional)
- `informant`: Foreign key to Informant
- `deceased`: Foreign key to Deceased (optional)
- `amount`: Base amount (DecimalField)
- `additional_fees`: Extra charges (DecimalField, default 0)
- `tax`: Tax amount (DecimalField, default 0)
- `status`: Invoice status (CharField, choices: pending/paid/overdue/cancelled)
- `due_date`: Payment deadline (DateField)
- `notes`: Additional information (TextField, optional)
- `created_by`: Foreign key to User
- `created_at`: Creation timestamp (DateTimeField)
- `updated_at`: Last update timestamp (DateTimeField)

**Properties**:
- `total_amount`: Returns amount + additional_fees + tax
- `amount_paid`: Returns sum of completed transactions
- `balance`: Returns total_amount - amount_paid

**Behaviors**:
- Automatically marked as "paid" when balance reaches zero

**Relationships**:
- One-to-One with Quote
- Many-to-One with Informant
- Many-to-One with Deceased
- Many-to-One with User
- One-to-Many with Transaction (related_name: `transactions`)

### Transaction
Payment records for invoices.

**Fields**:
- `transaction_number`: Unique identifier (CharField, auto-generated as TXN-YYYYMMDDHHMMSS-XXXX)
- `invoice`: Foreign key to Invoice
- `amount`: Payment amount (DecimalField)
- `payment_method`: Method used (CharField, choices: cash/card/bank_transfer/mobile_money/cheque)
- `reference_number`: External reference (CharField, optional)
- `status`: Transaction status (CharField, choices: pending/completed/failed/refunded)
- `notes`: Additional information (TextField, optional)
- `processed_by`: Foreign key to User
- `transaction_date`: Transaction timestamp (DateTimeField)
- `updated_at`: Last update timestamp (DateTimeField)

**Behaviors**:
- When status is "completed", checks if invoice is fully paid and updates invoice status

**Relationships**:
- Many-to-One with Invoice
- Many-to-One with User

### SearchLog
Automatic logging of all search queries for analytics.

**Fields**:
- `query`: Search term used (CharField, max 100 chars)
- `result_count`: Number of results found (IntegerField)
- `timestamp`: When search occurred (DateTimeField, auto-generated)

**Usage**:
- Automatically created on every search
- Used for analytics dashboard
- Exportable as CSV

## 👥 User Roles & Permissions

### Permission System
The system uses Django's built-in permission system with granular control over operations.

### Superuser (Administrator)
**Capabilities**:
- Full access to all features and data
- Access to Django admin panel
- Create/modify/delete users
- Assign permissions and groups
- System configuration

**Use Case**: System administrators, IT staff

### Cemetery Manager
**Required Permissions**:
- `records.add_graveyard`, `records.change_graveyard`, `records.view_graveyard`, `records.delete_graveyard`
- `records.add_gravestand`, `records.change_gravestand`, `records.view_gravestand`, `records.delete_gravestand`
- `records.add_deceased`, `records.change_deceased`, `records.view_deceased`, `records.delete_deceased`
- `records.add_informant`, `records.change_informant`, `records.view_informant`, `records.delete_informant`

**Capabilities**:
- Manage graveyards and grave stands
- Add/edit deceased records
- Manage informants
- Bulk CSV upload
- Search records
- Assign graves to deceased

**Use Case**: Cemetery operations staff, records managers

### Financial Manager
**Required Permissions**:
- `records.add_quote`, `records.change_quote`, `records.view_quote`, `records.delete_quote`
- `records.add_invoice`, `records.change_invoice`, `records.view_invoice`, `records.delete_invoice`
- `records.add_transaction`, `records.change_transaction`, `records.view_transaction`, `records.delete_transaction`

**Capabilities**:
- Create and manage quotes
- Generate and track invoices
- Record payments and transactions
- View financial reports
- Export financial data

**Use Case**: Accounting staff, financial administrators

### Viewer/Receptionist
**Required Permissions**:
- `records.view_graveyard`, `records.view_gravestand`, `records.view_deceased`, `records.view_informant`
- `records.view_searchlog`

**Capabilities**:
- Search deceased records
- View graveyard information
- View grave stand availability
- View analytics dashboard
- Export search logs

**Restrictions**:
- Cannot modify data
- Cannot access financial information
- Cannot upload CSV

**Use Case**: Front desk staff, customer service representatives

### Regular User (No Special Permissions)
**Capabilities**:
- View public landing page
- Login to system
- Access dashboard (limited view)

**Restrictions**:
- No data modification
- Limited view access
- Cannot access admin features

**Use Case**: Limited access accounts, temporary users

### Permission Groups (Recommended Setup)
Create permission groups in Django admin to simplify user management:

1. **Admin Group**: All permissions
2. **Manager Group**: Cemetery + Records permissions
3. **Financial Group**: Quotes + Invoices + Transactions permissions
4. **Viewer Group**: View-only permissions
5. **Staff Group**: Add/Change/View permissions for core models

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

## 💰 Financial Management

### Quote Workflow
1. **Create Quote**:
   - Select informant (client)
   - Choose available grave stand
   - Price automatically populates from grave stand
   - Add any additional fees
   - Set validity period (default 30 days)
   - Status: Pending

2. **Review & Update**:
   - Client reviews quote
   - Update status: Accepted, Rejected, or Expired

3. **Convert to Invoice** (for Accepted quotes):
   - System creates invoice from quote
   - Links invoice to quote
   - Preserves all quote details

### Invoice & Payment Workflow
1. **Create/Receive Invoice**:
   - From accepted quote OR
   - Create standalone invoice
   - Set due date
   - Status: Pending

2. **Record Payment**:
   - Create transaction record
   - Select payment method
   - Enter amount
   - Add reference number
   - Status: Completed

3. **Auto-Update**:
   - System calculates balance
   - When balance = 0, invoice status → Paid
   - Track partial payments

### Payment Methods Supported
- **Cash**: Physical currency payments
- **Card**: Credit/debit card transactions
- **Bank Transfer**: Direct bank transfers
- **Mobile Money**: Mobile payment services
- **Cheque**: Check payments

### Financial Reports
- **Revenue Summary**: Total collected, pending, overdue
- **Transaction History**: All payment records
- **Invoice Status**: Track outstanding invoices
- **Export**: CSV export for accounting software

## 🔗 API Endpoints

### Public Endpoints (No Authentication Required)
| URL | View | Method | Description |
|-----|------|--------|-------------|
| `/` | Landing Page | GET | Public homepage with features |
| `/login/` | Login | GET/POST | User authentication |
| `/register/` | Register | GET/POST | User self-registration (requires admin approval) |
| `/search/` | Search Records | GET | Search deceased by name |

### Dashboard & Analytics
| URL | View | Method | Auth | Permission |
|-----|------|--------|------|------------|
| `/dashboard/` or `/enhanced-dashboard/` | Dashboard | GET | Optional | None |
| `/analytics/` | Analytics | GET | Yes | `view_searchlog` |
| `/export-logs/` | Export Search Logs | GET | Yes | `view_searchlog` |

### Graveyard Management
| URL | View | Method | Auth | Permission |
|-----|------|--------|------|------------|
| `/graveyards/` | List Graveyards | GET | Yes | `view_graveyard` |
| `/graveyards/create/` | Create Graveyard | GET/POST | Yes | `add_graveyard` |
| `/graveyards/<id>/` | Graveyard Detail | GET | Yes | `view_graveyard` |
| `/graveyards/<id>/update/` | Update Graveyard | GET/POST | Yes | `change_graveyard` |
| `/graveyards/<id>/delete/` | Delete Graveyard | POST | Yes | `delete_graveyard` |

### Grave Stand Management
| URL | View | Method | Auth | Permission |
|-----|------|--------|------|------------|
| `/gravestands/` | List Grave Stands | GET | Yes | `view_gravestand` |
| `/gravestands/create/` | Create Stand | GET/POST | Yes | `add_gravestand` |
| `/gravestands/<id>/` | Stand Detail | GET | Yes | `view_gravestand` |
| `/gravestands/<id>/update/` | Update Stand | GET/POST | Yes | `change_gravestand` |
| `/gravestands/<id>/delete/` | Delete Stand | POST | Yes | `delete_gravestand` |

### Deceased Records
| URL | View | Method | Auth | Permission |
|-----|------|--------|------|------------|
| `/deceased/` | List Deceased | GET | Yes | `view_deceased` |
| `/deceased/create/` | Add Deceased | GET/POST | Yes | `add_deceased` |
| `/deceased/<id>/` | Deceased Detail | GET | Yes | `view_deceased` |
| `/deceased/<id>/update/` | Update Deceased | GET/POST | Yes | `change_deceased` |
| `/deceased/<id>/delete/` | Delete Deceased | POST | Yes | `delete_deceased` |
| `/assign-grave/` | Assign Grave | GET/POST | Yes | `change_deceased` |
| `/bulk-upload/` | CSV Upload | GET/POST | Yes | `add_deceased` |

### Informant Management
| URL | View | Method | Auth | Permission |
|-----|------|--------|------|------------|
| `/informants/` | List Informants | GET | Yes | `view_informant` |
| `/informants/create/` | Create Informant | GET/POST | Yes | `add_informant` |
| `/informants/<id>/` | Informant Detail | GET | Yes | `view_informant` |
| `/informants/<id>/update/` | Update Informant | GET/POST | Yes | `change_informant` |
| `/informants/<id>/delete/` | Delete Informant | POST | Yes | `delete_informant` |

### Financial - Quotes
| URL | View | Method | Auth | Permission |
|-----|------|--------|------|------------|
| `/quotes/` | List Quotes | GET | Yes | `view_quote` |
| `/quotes/create/` | Create Quote | GET/POST | Yes | `add_quote` |
| `/quotes/<id>/` | Quote Detail | GET | Yes | `view_quote` |
| `/quotes/<id>/update/` | Update Quote | GET/POST | Yes | `change_quote` |
| `/quotes/<id>/delete/` | Delete Quote | POST | Yes | `delete_quote` |
| `/quotes/<id>/convert/` | Convert to Invoice | POST | Yes | `add_invoice` |

### Financial - Invoices
| URL | View | Method | Auth | Permission |
|-----|------|--------|------|------------|
| `/invoices/` | List Invoices | GET | Yes | `view_invoice` |
| `/invoices/create/` | Create Invoice | GET/POST | Yes | `add_invoice` |
| `/invoices/<id>/` | Invoice Detail | GET | Yes | `view_invoice` |
| `/invoices/<id>/update/` | Update Invoice | GET/POST | Yes | `change_invoice` |
| `/invoices/<id>/delete/` | Delete Invoice | POST | Yes | `delete_invoice` |

### Financial - Transactions
| URL | View | Method | Auth | Permission |
|-----|------|--------|------|------------|
| `/transactions/` | List Transactions | GET | Yes | `view_transaction` |
| `/transactions/create/` | Record Transaction | GET/POST | Yes | `add_transaction` |
| `/transactions/<id>/` | Transaction Detail | GET | Yes | `view_transaction` |
| `/transactions/<id>/update/` | Update Transaction | GET/POST | Yes | `change_transaction` |
| `/transactions/<id>/delete/` | Delete Transaction | POST | Yes | `delete_transaction` |
| `/financial-report/` | Financial Report | GET | Yes | `view_transaction` |

### User Management
| URL | View | Method | Auth | Permission |
|-----|------|--------|------|------------|
| `/users/` | List Users | GET | Yes | Staff Status |
| `/users/create/` | Create User | GET/POST | Yes | Staff Status |
| `/users/<id>/edit/` | Edit User | GET/POST | Yes | Staff Status |
| `/logout/` | Logout | GET | Yes | None |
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

## 🚀 Production Deployment

### Pre-Deployment Checklist

#### Security Configuration
- [ ] Change `SECRET_KEY` to random value (use Django's `get_random_secret_key()`)
- [ ] Set `DEBUG = False`
- [ ] Configure `ALLOWED_HOSTS` with your domain(s)
- [ ] Set up HTTPS/SSL certificates
- [ ] Configure CSRF trusted origins
- [ ] Use environment variables for sensitive data
- [ ] Set up secure password policies

#### Database Migration
- [ ] Switch from SQLite to PostgreSQL or MySQL
- [ ] Update `DATABASES` configuration in settings.py
- [ ] Install database adapter: `psycopg2-binary` (PostgreSQL) or `mysqlclient` (MySQL)
- [ ] Run migrations on production database
- [ ] Set up database backups (daily recommended)

#### Static Files & Media
- [ ] Run `python manage.py collectstatic`
- [ ] Configure static file serving (Nginx/Apache)
- [ ] Set up media file storage
- [ ] Configure CDN (optional, for better performance)

#### Web Server Setup
- [ ] Install and configure Gunicorn or uWSGI
- [ ] Set up Nginx or Apache as reverse proxy
- [ ] Configure supervisor or systemd for process management
- [ ] Set appropriate file permissions

#### Email Configuration
- [ ] Configure email backend (SMTP server)
- [ ] Set `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_USE_TLS`
- [ ] Configure `DEFAULT_FROM_EMAIL`
- [ ] Test password reset functionality

#### Logging & Monitoring
- [ ] Set up proper logging (file-based or service)
- [ ] Configure error reporting (Sentry recommended)
- [ ] Set up application monitoring
- [ ] Configure backup and restore procedures

#### Performance Optimization
- [ ] Enable Django caching (Redis/Memcached)
- [ ] Optimize database queries
- [ ] Set up database connection pooling
- [ ] Configure CDN for static files
- [ ] Enable GZIP compression

### Example Production Settings
```python
# settings.py for production
import os
from pathlib import Path

DEBUG = False
ALLOWED_HOSTS = ['yourdomain.com', 'www.yourdomain.com']

# Database
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.environ.get('DB_NAME'),
        'USER': os.environ.get('DB_USER'),
        'PASSWORD': os.environ.get('DB_PASSWORD'),
        'HOST': os.environ.get('DB_HOST'),
        'PORT': os.environ.get('DB_PORT', '5432'),
    }
}

# Security
SECRET_KEY = os.environ.get('SECRET_KEY')
CSRF_COOKIE_SECURE = True
SESSION_COOKIE_SECURE = True
SECURE_SSL_REDIRECT = True
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True

# Static files
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')
STATIC_URL = '/static/'

# Email
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = os.environ.get('EMAIL_HOST')
EMAIL_PORT = int(os.environ.get('EMAIL_PORT', 587))
EMAIL_USE_TLS = True
EMAIL_HOST_USER = os.environ.get('EMAIL_HOST_USER')
EMAIL_HOST_PASSWORD = os.environ.get('EMAIL_HOST_PASSWORD')

# Logging
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'file': {
            'level': 'ERROR',
            'class': 'logging.FileHandler',
            'filename': '/var/log/django/error.log',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['file'],
            'level': 'ERROR',
            'propagate': True,
        },
    },
}
```

### Deployment Platforms

#### Option 1: VPS (DigitalOcean, Linode, AWS EC2)
1. Set up Ubuntu server
2. Install Python, PostgreSQL, Nginx
3. Clone repository
4. Set up virtual environment
5. Install dependencies
6. Configure Gunicorn + Nginx
7. Set up SSL with Let's Encrypt

#### Option 2: Platform as a Service (Heroku, Railway, Render)
1. Create account on platform
2. Connect GitHub repository
3. Add PostgreSQL addon
4. Configure environment variables
5. Deploy from main branch
6. Run migrations

#### Option 3: Docker Container
```dockerfile
FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN python manage.py collectstatic --noinput
CMD ["gunicorn", "cemetery_system.wsgi:application", "--bind", "0.0.0.0:8000"]
```

### Backup Strategy
- **Database**: Daily automated backups with 30-day retention
- **Media Files**: Weekly backups to cloud storage
- **Configuration**: Version control for settings and code
- **Test Restores**: Monthly restore tests to verify backup integrity

## 📝 Important Notes

### System Behavior
- Search is case-insensitive and matches partial names
- All searches are automatically logged for analytics (cannot be disabled)
- Analytics dashboard shows data from current year only
- Pagination displays 10 results per page (configurable in views.py)
- Time zone defaults to UTC (configurable in settings.py)

### Data Management
- Graveyards and grave stands have unique identifiers
- Grave stand status automatically updates when assigned to deceased
- Invoice status automatically updates when fully paid
- Quote numbers auto-generate with timestamp format
- Transaction numbers include random suffix for uniqueness

### Financial Notes
- All amounts stored as DecimalField for precision
- Currency symbol ($) can be changed in templates
- Tax calculation is manual (future: tax rate configuration)
- Partial payments are supported
- Overdue invoices require manual status update

### Limitations
- SQLite not recommended for production (concurrent write limitations)
- No built-in email notifications (requires custom implementation)
- Single currency support (extensible for multi-currency)
- Basic reporting (extensible with custom queries)

## 🎯 Quick Start Checklist

### Initial Setup
- [ ] Create virtual environment
- [ ] Install Django 5.2.3 and dependencies
- [ ] Run migrations (`python manage.py migrate`)
- [ ] Create superuser (`python manage.py createsuperuser`)
- [ ] Start development server (`python manage.py runserver`)

### Configuration
- [ ] Access admin panel and create test data
- [ ] Create at least one graveyard with grave stands
- [ ] Create at least one informant
- [ ] Set up permission groups (optional)
- [ ] Create test users with different permission levels

### Testing Features
- [ ] Login at http://127.0.0.1:8000/login/
- [ ] View enhanced dashboard
- [ ] Create graveyard with auto-generated stands
- [ ] Add deceased record with grave assignment
- [ ] Create quote for client
- [ ] Convert quote to invoice
- [ ] Record transaction
- [ ] Search deceased records
- [ ] View analytics dashboard
- [ ] Export search logs and financial reports

### Optional Enhancements
- [ ] Customize templates for your organization
- [ ] Add organization logo
- [ ] Configure email notifications
- [ ] Set up automated backups
- [ ] Create custom reports

## 🆘 Getting Help

### Resources
- **Django Documentation**: https://docs.djangoproject.com/en/5.2/
- **Bootstrap Documentation**: https://getbootstrap.com/docs/5.3/
- **Python Documentation**: https://docs.python.org/3/

### Common Issues
See [Troubleshooting](#troubleshooting) section above for solutions to common problems.

### Support
For system-specific support:
1. Check CLAUDE.md for development guidelines
2. Review git commit history for recent changes
3. Check Django error logs in development mode
4. Use Django shell for debugging: `python manage.py shell`

---

**Last Updated**: October 2025
**Django Version**: 5.2.3
**Python Version**: 3.8+

Made with ❤️ for cemetery management professionals