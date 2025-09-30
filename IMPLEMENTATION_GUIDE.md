# Cemetery Management System - Implementation Guide

## 🚀 Quick Start

### 1. Install Dependencies

```bash
# Activate your virtual environment
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install required packages
pip install django==5.2.3
pip install openpyxl  # For Excel file support
```

### 2. Run Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 3. Set Up RBAC (Role-Based Access Control)

```bash
python manage.py setup_rbac
```

This creates 4 user groups:
- **ADMIN**: Full system access
- **MANAGER**: View all, manage quotes/invoices, view analytics
- **CASHIER**: Process payments, view invoices
- **GRAVE_CREATOR**: Manage grave stands only

### 4. Create Superuser

```bash
python manage.py createsuperuser
```

### 5. Run the Server

```bash
python manage.py runserver
```

Visit: http://127.0.0.1:8000/

---

## 📊 NEW FEATURES IMPLEMENTED

### 1. Grave Stand Management
**Models**: `GraveStand`
- Fields: `stand_number`, `section`, `size`, `status` (available/reserved/occupied), `price`, `graveyard`
- Auto-updates status to "occupied" when assigned to deceased

**URLs**:
- List: `/gravestands/`
- Create: `/gravestands/create/`
- Detail: `/gravestands/<id>/`
- Update: `/gravestands/<id>/update/`
- Delete: `/gravestands/<id>/delete/`

**Permissions Required**:
- View: `records.view_gravestand`
- Add: `records.add_gravestand`
- Change: `records.change_gravestand`
- Delete: `records.delete_gravestand`

### 2. Informant Management
**Models**: `Informant`
- Fields: `name`, `contact`, `relation`, `id_number`, `address`
- Linked to deceased persons

**URLs**:
- List: `/informants/`
- Create: `/informants/create/`
- Detail: `/informants/<id>/`
- Update: `/informants/<id>/update/`

### 3. Enhanced Deceased Management
**Model Updates**: `Deceased`
- NEW Fields: `date_of_birth`, `id_number` (unique), `grave_stand` (OneToOne), `informant` (Foreign Key), `burial_date`
- Automatic grave assignment validation

**URLs**:
- List: `/deceased/`
- Create: `/deceased/create/`
- Detail: `/deceased/<id>/`
- Update: `/deceased/<id>/update/`

### 4. Grave Assignment
**Feature**: Assign deceased to available grave stands
- Prevents double-assignment
- Auto-marks grave as "occupied"
- URL: `/assign-grave/`

### 5. Bulk Upload (CSV/Excel)
**Feature**: Upload multiple deceased records
- Supports: CSV, Excel (.xlsx, .xls)
- URL: `/bulk-upload/`

**Required CSV Columns**:
```csv
name,id_number,date_of_death,graveyard_name,graveyard_number,date_of_birth,burial_date,cause_of_death,informant_name,informant_contact,informant_relation,grave_stand_number
```

**Optional Columns**: `date_of_birth`, `burial_date`, `informant_*`, `grave_stand_number`

**Date Formats Supported**: `YYYY-MM-DD`, `DD/MM/YYYY`, `MM/DD/YYYY`

### 6. Financial Management

#### Quotes
**Model**: `Quote`
- Auto-generated quote numbers: `QT-YYYYMMDDHHmmss`
- Fields: `informant`, `grave_stand`, `amount`, `additional_fees`, `notes`, `status`, `valid_until`
- Can be converted to invoices

**URLs**:
- List: `/quotes/`
- Create: `/quotes/create/`
- Detail: `/quotes/<id>/`
- Update: `/quotes/<id>/update/`
- Convert to Invoice: `/quotes/<id>/convert-to-invoice/`

#### Invoices
**Model**: `Invoice`
- Auto-generated invoice numbers: `INV-YYYYMMDDHHmmss`
- Fields: `quote`, `informant`, `deceased`, `amount`, `additional_fees`, `tax`, `status`, `due_date`
- Auto-calculates: `total_amount`, `amount_paid`, `balance`
- Auto-updates status to "paid" when fully paid

**URLs**:
- List: `/invoices/`
- Create: `/invoices/create/`
- Detail: `/invoices/<id>/`
- Update: `/invoices/<id>/update/`
- Print: `/invoices/<id>/print/`

**Status Values**:
- `pending`: Not yet paid
- `paid`: Fully paid
- `overdue`: Past due date
- `cancelled`: Cancelled invoice

#### Transactions
**Model**: `Transaction`
- Auto-generated transaction numbers: `TXN-YYYYMMDDHHmmss-XXXX`
- Fields: `invoice`, `amount`, `payment_method`, `reference_number`, `status`
- Payment Methods: Cash, Card, Bank Transfer, Mobile Money, Cheque
- Auto-updates invoice status when payment completes

**URLs**:
- List: `/transactions/`
- Create: `/transactions/create/`
- Detail: `/transactions/<id>/`
- Receipt: `/transactions/<id>/receipt/`

### 7. Enhanced Analytics Dashboard

**URL**: `/enhanced-dashboard/` or `/`

**Metrics Displayed**:
- Grave Statistics (total, available, occupied, reserved)
- Deceased Statistics (total, this month, this year)
- Financial Statistics (revenue, outstanding, overdue)
- Deaths by Month (last 12 months) - Chart.js visualization
- Recent Activities

**Chart**: Line chart showing death trends over 12 months

### 8. Financial Reports

**URL**: `/financial-report/`

**Features**:
- Date range filtering
- Total invoiced vs paid vs outstanding
- Payment method breakdown
- Overdue invoices tracking

---

## 🎨 TEMPLATE STRUCTURE

You need to create these templates in `records/templates/records/`:

### Core Templates

1. **base_enhanced.html** - New base template with sidebar navigation
2. **enhanced_dashboard.html** - Dashboard with charts and metrics

### Grave Stand Templates
3. **gravestand_list.html** - List all grave stands with filters
4. **gravestand_detail.html** - Grave stand details
5. **gravestand_form.html** - Create/Edit grave stand
6. **gravestand_confirm_delete.html** - Delete confirmation

### Informant Templates
7. **informant_list.html** - List all informants
8. **informant_detail.html** - Informant details
9. **informant_form.html** - Create/Edit informant

### Deceased Templates
10. **deceased_list.html** - List deceased with search
11. **deceased_detail.html** - Deceased details with activities/invoices
12. **deceased_form.html** - Create/Edit deceased

### Assignment & Upload
13. **assign_grave.html** - Assign deceased to grave
14. **bulk_upload.html** - Bulk upload interface

### Financial Templates
15. **quote_list.html** - List quotes
16. **quote_detail.html** - Quote details
17. **quote_form.html** - Create/Edit quote
18. **invoice_list.html** - List invoices
19. **invoice_detail.html** - Invoice details with transactions
20. **invoice_form.html** - Create/Edit invoice
21. **invoice_print.html** - Printable invoice (no nav/sidebar)
22. **transaction_list.html** - List transactions
23. **transaction_detail.html** - Transaction details
24. **transaction_form.html** - Record transaction
25. **transaction_receipt.html** - Printable receipt
26. **financial_report.html** - Financial reports

### Example Base Template Structure

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{% block title %}Cemetery Management System{% endblock %}</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.1/font/bootstrap-icons.css">
    {% block extra_css %}{% endblock %}
</head>
<body>
    <div class="container-fluid">
        <div class="row">
            <!-- Sidebar -->
            <nav class="col-md-3 col-lg-2 d-md-block bg-dark sidebar vh-100 position-sticky top-0">
                <div class="position-sticky pt-3">
                    <h5 class="text-white px-3 mb-4">Cemetery System</h5>

                    <ul class="nav flex-column">
                        <li class="nav-item">
                            <a class="nav-link text-white" href="{% url 'enhanced_dashboard' %}">
                                <i class="bi bi-speedometer2"></i> Dashboard
                            </a>
                        </li>

                        {% if perms.records.view_gravestand %}
                        <li class="nav-item">
                            <a class="nav-link text-white" href="{% url 'gravestand_list' %}">
                                <i class="bi bi-grid-3x3"></i> Grave Stands
                            </a>
                        </li>
                        {% endif %}

                        {% if perms.records.view_deceased %}
                        <li class="nav-item">
                            <a class="nav-link text-white" href="{% url 'deceased_list' %}">
                                <i class="bi bi-people"></i> Deceased
                            </a>
                        </li>
                        {% endif %}

                        {% if perms.records.view_informant %}
                        <li class="nav-item">
                            <a class="nav-link text-white" href="{% url 'informant_list' %}">
                                <i class="bi bi-person-badge"></i> Informants
                            </a>
                        </li>
                        {% endif %}

                        {% if perms.records.view_quote %}
                        <li class="nav-item">
                            <a class="nav-link text-white" href="{% url 'quote_list' %}">
                                <i class="bi bi-file-earmark-text"></i> Quotes
                            </a>
                        </li>
                        {% endif %}

                        {% if perms.records.view_invoice %}
                        <li class="nav-item">
                            <a class="nav-link text-white" href="{% url 'invoice_list' %}">
                                <i class="bi bi-receipt"></i> Invoices
                            </a>
                        </li>
                        {% endif %}

                        {% if perms.records.view_transaction %}
                        <li class="nav-item">
                            <a class="nav-link text-white" href="{% url 'transaction_list' %}">
                                <i class="bi bi-currency-dollar"></i> Transactions
                            </a>
                        </li>
                        {% endif %}

                        {% if perms.records.change_deceased %}
                        <li class="nav-item">
                            <a class="nav-link text-white" href="{% url 'assign_grave' %}">
                                <i class="bi bi-link-45deg"></i> Assign Grave
                            </a>
                        </li>
                        {% endif %}

                        {% if perms.records.add_deceased %}
                        <li class="nav-item">
                            <a class="nav-link text-white" href="{% url 'bulk_upload' %}">
                                <i class="bi bi-upload"></i> Bulk Upload
                            </a>
                        </li>
                        {% endif %}

                        <li class="nav-item">
                            <a class="nav-link text-white" href="{% url 'search_deceased' %}">
                                <i class="bi bi-search"></i> Search
                            </a>
                        </li>

                        {% if perms.records.view_searchlog %}
                        <li class="nav-item">
                            <a class="nav-link text-white" href="{% url 'analytics' %}">
                                <i class="bi bi-graph-up"></i> Analytics
                            </a>
                        </li>
                        {% endif %}
                    </ul>

                    <hr class="text-white">

                    <div class="px-3">
                        {% if user.is_authenticated %}
                            <p class="text-white small mb-1">
                                <i class="bi bi-person-circle"></i> {{ user.username }}
                            </p>
                            <p class="text-muted small mb-2">
                                {% for group in user.groups.all %}
                                    <span class="badge bg-secondary">{{ group.name }}</span>
                                {% endfor %}
                            </p>
                            <a href="{% url 'logout' %}" class="btn btn-outline-light btn-sm w-100">
                                <i class="bi bi-box-arrow-right"></i> Logout
                            </a>
                        {% else %}
                            <a href="{% url 'login' %}" class="btn btn-outline-light btn-sm w-100">
                                <i class="bi bi-box-arrow-in-right"></i> Login
                            </a>
                        {% endif %}
                    </div>
                </div>
            </nav>

            <!-- Main Content -->
            <main class="col-md-9 ms-sm-auto col-lg-10 px-md-4 py-4">
                {% if messages %}
                    {% for message in messages %}
                        <div class="alert alert-{{ message.tags }} alert-dismissible fade show" role="alert">
                            {{ message }}
                            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
                        </div>
                    {% endfor %}
                {% endif %}

                {% block content %}{% endblock %}
            </main>
        </div>
    </div>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    {% block extra_js %}{% endblock %}
</body>
</html>
```

---

## 🔐 ASSIGNING ROLES TO USERS

### Via Django Admin

1. Go to `/admin/`
2. Click on **Users**
3. Select a user
4. Scroll to **Groups** section
5. Add user to appropriate group(s): ADMIN, MANAGER, CASHIER, or GRAVE_CREATOR
6. Save

### Via Django Shell

```python
python manage.py shell

from django.contrib.auth.models import User, Group

# Get user
user = User.objects.get(username='john_doe')

# Assign to CASHIER group
cashier_group = Group.objects.get(name='CASHIER')
user.groups.add(cashier_group)

# Or assign to multiple groups
manager_group = Group.objects.get(name='MANAGER')
user.groups.set([cashier_group, manager_group])

user.save()
```

---

## 📝 CSV BULK UPLOAD FORMAT

### Minimum Required Fields

```csv
name,id_number,date_of_death,graveyard_name,graveyard_number
John Doe,ID123456,2024-01-15,Warren Hills Cemetery,GY-001
Jane Smith,ID789012,2024-02-20,Sunset Memorial,GY-002
```

### Full Format with All Fields

```csv
name,id_number,date_of_birth,date_of_death,burial_date,cause_of_death,graveyard_name,graveyard_number,informant_name,informant_contact,informant_relation,grave_stand_number
John Doe,ID123456,1945-05-10,2024-01-15,2024-01-17,Natural Causes,Warren Hills Cemetery,GY-001,Mary Doe,555-1234,Daughter,A-101
Jane Smith,ID789012,1950-08-22,2024-02-20,2024-02-22,Heart Disease,Sunset Memorial,GY-002,Bob Smith,555-5678,Son,B-205
```

**Notes**:
- Dates must be in `YYYY-MM-DD` format (or `DD/MM/YYYY`, `MM/DD/YYYY`)
- `id_number` must be unique
- If `grave_stand_number` is provided, it must exist and be available
- Informant will be created if `informant_name` is provided
- Graveyard will be created if it doesn't exist

---

## 🎯 ROLE PERMISSIONS MATRIX

| Action | ADMIN | MANAGER | CASHIER | GRAVE_CREATOR |
|--------|-------|---------|---------|---------------|
| View Dashboard | ✅ | ✅ | ✅ | ✅ |
| Manage Grave Stands | ✅ | ✅ | ❌ | ✅ |
| View Deceased | ✅ | ✅ | ✅ | ❌ |
| Add/Edit Deceased | ✅ | ✅ | ❌ | ❌ |
| Assign Graves | ✅ | ✅ | ❌ | ❌ |
| Bulk Upload | ✅ | ✅ | ❌ | ❌ |
| View Quotes | ✅ | ✅ | ❌ | ❌ |
| Create/Edit Quotes | ✅ | ✅ | ❌ | ❌ |
| View Invoices | ✅ | ✅ | ✅ | ❌ |
| Create/Edit Invoices | ✅ | ✅ | ❌ | ❌ |
| View Transactions | ✅ | ✅ | ✅ | ❌ |
| Record Payments | ✅ | ✅ | ✅ | ❌ |
| View Analytics | ✅ | ✅ | ❌ | ❌ |
| Access Admin Panel | ✅ | ❌ | ❌ | ❌ |

---

## 🧪 TESTING THE SYSTEM

### 1. Create Test Data via Admin

1. Go to `/admin/`
2. Create a Graveyard
3. Create multiple Grave Stands (various statuses)
4. Create Informants
5. Create Deceased records

### 2. Test Grave Assignment

1. Go to `/assign-grave/`
2. Select unassigned deceased
3. Select available grave stand
4. Submit → Grave status should change to "occupied"

### 3. Test Financial Flow

1. Create a Quote (`/quotes/create/`)
2. Change status to "Accepted"
3. Convert to Invoice (`/quotes/<id>/convert-to-invoice/`)
4. Record Payment (`/transactions/create/`)
5. Invoice status should update to "Paid"

### 4. Test Bulk Upload

1. Create CSV file with sample data
2. Go to `/bulk-upload/`
3. Upload file
4. Check success/error counts

---

## 🐛 TROUBLESHOOTING

### Migration Errors

```bash
# Delete database and migrations
rm db.sqlite3
find . -path "*/migrations/*.py" -not -name "__init__.py" -delete
find . -path "*/migrations/*.pyc" -delete

# Recreate
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py setup_rbac
```

### Permission Denied Errors

1. Check user is logged in
2. Check user is in correct group
3. Run `python manage.py setup_rbac` to refresh permissions

### Template Not Found

Ensure templates are in correct directory:
```
records/
  templates/
    records/
      enhanced_dashboard.html
      gravestand_list.html
      ... etc
```

---

## 📚 API QUICK REFERENCE

All URLs relative to `/`:

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/` | GET | Enhanced Dashboard |
| `/gravestands/` | GET | List grave stands |
| `/gravestands/create/` | GET/POST | Create grave stand |
| `/deceased/` | GET | List deceased |
| `/deceased/create/` | GET/POST | Create deceased |
| `/assign-grave/` | GET/POST | Assign grave |
| `/bulk-upload/` | GET/POST | Bulk upload |
| `/quotes/` | GET | List quotes |
| `/quotes/create/` | GET/POST | Create quote |
| `/invoices/` | GET | List invoices |
| `/invoices/<id>/print/` | GET | Print invoice |
| `/transactions/` | GET | List transactions |
| `/transactions/create/` | GET/POST | Record payment |
| `/financial-report/` | GET | Financial report |

---

## 🎉 SUCCESS!

Your cemetery management system now has:

✅ Complete grave stand management with CRUD operations
✅ Enhanced deceased tracking with informants
✅ Automated grave assignment with validation
✅ Bulk CSV/Excel upload with error handling
✅ Complete financial system (Quotes → Invoices → Transactions)
✅ Role-based access control (4 user roles)
✅ Enhanced analytics dashboard with charts
✅ Financial reporting
✅ Printable invoices and receipts

**Next Steps**:
1. Create the template files (use examples above)
2. Customize company information in invoice/receipt templates
3. Add custom CSS styling if needed
4. Set up email notifications (optional)
5. Deploy to production server

Need help? Check the main README.md for additional documentation!