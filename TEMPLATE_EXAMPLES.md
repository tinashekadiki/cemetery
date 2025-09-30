# Template Examples for Cemetery Management System

## Base Template Structure

All templates should extend `base_enhanced.html`:

```django
{% extends 'records/base_enhanced.html' %}

{% block title %}Your Page Title{% endblock %}

{% block content %}
<!-- Your content here -->
{% endblock %}
```

---

## 1. LIST VIEW TEMPLATE (Example: gravestand_list.html)

```django
{% extends 'records/base_enhanced.html' %}

{% block title %}Grave Stands - Cemetery System{% endblock %}

{% block content %}
<div class="d-flex justify-content-between flex-wrap flex-md-nowrap align-items-center pt-3 pb-2 mb-3 border-bottom">
    <h1 class="h2"><i class="bi bi-grid-3x3"></i> Grave Stands</h1>
    <div class="btn-toolbar mb-2 mb-md-0">
        {% if perms.records.add_gravestand %}
        <a href="{% url 'gravestand_create' %}" class="btn btn-primary">
            <i class="bi bi-plus-circle"></i> Add Grave Stand
        </a>
        {% endif %}
    </div>
</div>

<!-- Search and Filters -->
<div class="card mb-4">
    <div class="card-body">
        <form method="get" class="row g-3">
            <div class="col-md-4">
                <input type="text" name="search" class="form-control" placeholder="Search stand number..."
                       value="{{ request.GET.search }}">
            </div>
            <div class="col-md-3">
                <select name="status" class="form-select">
                    <option value="">All Statuses</option>
                    {% for value, label in status_choices %}
                    <option value="{{ value }}" {% if request.GET.status == value %}selected{% endif %}>
                        {{ label }}
                    </option>
                    {% endfor %}
                </select>
            </div>
            <div class="col-md-3">
                <select name="section" class="form-select">
                    <option value="">All Sections</option>
                    {% for section in sections %}
                    <option value="{{ section }}" {% if request.GET.section == section %}selected{% endif %}>
                        {{ section }}
                    </option>
                    {% endfor %}
                </select>
            </div>
            <div class="col-md-2">
                <button type="submit" class="btn btn-secondary w-100">
                    <i class="bi bi-search"></i> Filter
                </button>
            </div>
        </form>
    </div>
</div>

<!-- Results Table -->
<div class="card">
    <div class="card-body">
        <div class="table-responsive">
            <table class="table table-hover">
                <thead>
                    <tr>
                        <th>Stand Number</th>
                        <th>Section</th>
                        <th>Size</th>
                        <th>Status</th>
                        <th>Price</th>
                        <th>Graveyard</th>
                        <th>Actions</th>
                    </tr>
                </thead>
                <tbody>
                    {% for gravestand in gravestands %}
                    <tr>
                        <td><strong>{{ gravestand.stand_number }}</strong></td>
                        <td>{{ gravestand.section }}</td>
                        <td>{{ gravestand.size }}</td>
                        <td>
                            {% if gravestand.status == 'available' %}
                            <span class="badge bg-success">Available</span>
                            {% elif gravestand.status == 'occupied' %}
                            <span class="badge bg-danger">Occupied</span>
                            {% else %}
                            <span class="badge bg-warning">Reserved</span>
                            {% endif %}
                        </td>
                        <td>${{ gravestand.price }}</td>
                        <td>{{ gravestand.graveyard.name }}</td>
                        <td>
                            <a href="{% url 'gravestand_detail' gravestand.pk %}" class="btn btn-sm btn-info">
                                <i class="bi bi-eye"></i>
                            </a>
                            {% if perms.records.change_gravestand %}
                            <a href="{% url 'gravestand_update' gravestand.pk %}" class="btn btn-sm btn-warning">
                                <i class="bi bi-pencil"></i>
                            </a>
                            {% endif %}
                            {% if perms.records.delete_gravestand %}
                            <a href="{% url 'gravestand_delete' gravestand.pk %}" class="btn btn-sm btn-danger">
                                <i class="bi bi-trash"></i>
                            </a>
                            {% endif %}
                        </td>
                    </tr>
                    {% empty %}
                    <tr>
                        <td colspan="7" class="text-center text-muted">No grave stands found.</td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>

        <!-- Pagination -->
        {% if is_paginated %}
        <nav aria-label="Page navigation">
            <ul class="pagination justify-content-center">
                {% if page_obj.has_previous %}
                <li class="page-item">
                    <a class="page-link" href="?page=1{% if request.GET.search %}&search={{ request.GET.search }}{% endif %}">First</a>
                </li>
                <li class="page-item">
                    <a class="page-link" href="?page={{ page_obj.previous_page_number }}{% if request.GET.search %}&search={{ request.GET.search }}{% endif %}">Previous</a>
                </li>
                {% endif %}

                <li class="page-item active">
                    <span class="page-link">Page {{ page_obj.number }} of {{ page_obj.paginator.num_pages }}</span>
                </li>

                {% if page_obj.has_next %}
                <li class="page-item">
                    <a class="page-link" href="?page={{ page_obj.next_page_number }}{% if request.GET.search %}&search={{ request.GET.search }}{% endif %}">Next</a>
                </li>
                <li class="page-item">
                    <a class="page-link" href="?page={{ page_obj.paginator.num_pages }}{% if request.GET.search %}&search={{ request.GET.search }}{% endif %}">Last</a>
                </li>
                {% endif %}
            </ul>
        </nav>
        {% endif %}
    </div>
</div>
{% endblock %}
```

---

## 2. DETAIL VIEW TEMPLATE (Example: gravestand_detail.html)

```django
{% extends 'records/base_enhanced.html' %}

{% block title %}{{ gravestand.stand_number }} - Cemetery System{% endblock %}

{% block content %}
<div class="d-flex justify-content-between flex-wrap flex-md-nowrap align-items-center pt-3 pb-2 mb-3 border-bottom">
    <h1 class="h2"><i class="bi bi-grid-3x3"></i> Grave Stand: {{ gravestand.stand_number }}</h1>
    <div class="btn-toolbar mb-2 mb-md-0">
        <div class="btn-group me-2">
            <a href="{% url 'gravestand_list' %}" class="btn btn-sm btn-outline-secondary">
                <i class="bi bi-arrow-left"></i> Back to List
            </a>
            {% if perms.records.change_gravestand %}
            <a href="{% url 'gravestand_update' gravestand.pk %}" class="btn btn-sm btn-warning">
                <i class="bi bi-pencil"></i> Edit
            </a>
            {% endif %}
            {% if perms.records.delete_gravestand %}
            <a href="{% url 'gravestand_delete' gravestand.pk %}" class="btn btn-sm btn-danger">
                <i class="bi bi-trash"></i> Delete
            </a>
            {% endif %}
        </div>
    </div>
</div>

<div class="row">
    <div class="col-md-6">
        <div class="card">
            <div class="card-header bg-white">
                <h5 class="mb-0">Grave Stand Details</h5>
            </div>
            <div class="card-body">
                <table class="table table-borderless">
                    <tr>
                        <th width="40%">Stand Number:</th>
                        <td><strong>{{ gravestand.stand_number }}</strong></td>
                    </tr>
                    <tr>
                        <th>Section:</th>
                        <td>{{ gravestand.section }}</td>
                    </tr>
                    <tr>
                        <th>Size:</th>
                        <td>{{ gravestand.size }}</td>
                    </tr>
                    <tr>
                        <th>Status:</th>
                        <td>
                            {% if gravestand.status == 'available' %}
                            <span class="badge bg-success">Available</span>
                            {% elif gravestand.status == 'occupied' %}
                            <span class="badge bg-danger">Occupied</span>
                            {% else %}
                            <span class="badge bg-warning">Reserved</span>
                            {% endif %}
                        </td>
                    </tr>
                    <tr>
                        <th>Price:</th>
                        <td><strong>${{ gravestand.price }}</strong></td>
                    </tr>
                    <tr>
                        <th>Graveyard:</th>
                        <td>{{ gravestand.graveyard.name }} ({{ gravestand.graveyard.number }})</td>
                    </tr>
                    <tr>
                        <th>Created:</th>
                        <td>{{ gravestand.created_at|date:"M d, Y H:i" }}</td>
                    </tr>
                    <tr>
                        <th>Last Updated:</th>
                        <td>{{ gravestand.updated_at|date:"M d, Y H:i" }}</td>
                    </tr>
                </table>
            </div>
        </div>
    </div>

    <div class="col-md-6">
        {% if gravestand.status == 'occupied' and gravestand.deceased_person %}
        <div class="card">
            <div class="card-header bg-white">
                <h5 class="mb-0">Occupied By</h5>
            </div>
            <div class="card-body">
                <h6><i class="bi bi-person"></i> {{ gravestand.deceased_person.name }}</h6>
                <p class="text-muted mb-2">ID: {{ gravestand.deceased_person.id_number }}</p>
                <p class="mb-1"><strong>Date of Death:</strong> {{ gravestand.deceased_person.date_of_death|date:"M d, Y" }}</p>
                {% if gravestand.deceased_person.burial_date %}
                <p class="mb-1"><strong>Burial Date:</strong> {{ gravestand.deceased_person.burial_date|date:"M d, Y" }}</p>
                {% endif %}
                <a href="{% url 'deceased_detail' gravestand.deceased_person.pk %}" class="btn btn-sm btn-primary mt-3">
                    <i class="bi bi-eye"></i> View Full Details
                </a>
            </div>
        </div>
        {% else %}
        <div class="card bg-light">
            <div class="card-body text-center">
                <i class="bi bi-info-circle fs-1 text-muted"></i>
                <p class="text-muted mt-3 mb-0">This grave stand is {{ gravestand.status }}.</p>
            </div>
        </div>
        {% endif %}
    </div>
</div>
{% endblock %}
```

---

## 3. FORM TEMPLATE (Example: gravestand_form.html)

```django
{% extends 'records/base_enhanced.html' %}

{% block title %}
{% if object %}Edit{% else %}Add{% endif %} Grave Stand - Cemetery System
{% endblock %}

{% block content %}
<div class="d-flex justify-content-between flex-wrap flex-md-nowrap align-items-center pt-3 pb-2 mb-3 border-bottom">
    <h1 class="h2">
        <i class="bi bi-grid-3x3"></i>
        {% if object %}Edit{% else %}Add New{% endif %} Grave Stand
    </h1>
</div>

<div class="row">
    <div class="col-md-8">
        <div class="card">
            <div class="card-body">
                <form method="post">
                    {% csrf_token %}

                    {% if form.non_field_errors %}
                    <div class="alert alert-danger">
                        {{ form.non_field_errors }}
                    </div>
                    {% endif %}

                    <div class="mb-3">
                        <label for="{{ form.stand_number.id_for_label }}" class="form-label">
                            Stand Number <span class="text-danger">*</span>
                        </label>
                        {{ form.stand_number }}
                        {% if form.stand_number.errors %}
                        <div class="text-danger small mt-1">{{ form.stand_number.errors }}</div>
                        {% endif %}
                        {% if form.stand_number.help_text %}
                        <div class="form-text">{{ form.stand_number.help_text }}</div>
                        {% endif %}
                    </div>

                    <div class="mb-3">
                        <label for="{{ form.section.id_for_label }}" class="form-label">
                            Section <span class="text-danger">*</span>
                        </label>
                        {{ form.section }}
                        {% if form.section.errors %}
                        <div class="text-danger small mt-1">{{ form.section.errors }}</div>
                        {% endif %}
                    </div>

                    <div class="mb-3">
                        <label for="{{ form.size.id_for_label }}" class="form-label">
                            Size <span class="text-danger">*</span>
                        </label>
                        {{ form.size }}
                        {% if form.size.errors %}
                        <div class="text-danger small mt-1">{{ form.size.errors }}</div>
                        {% endif %}
                        <div class="form-text">e.g., Single, Double, Family</div>
                    </div>

                    <div class="mb-3">
                        <label for="{{ form.status.id_for_label }}" class="form-label">
                            Status <span class="text-danger">*</span>
                        </label>
                        {{ form.status }}
                        {% if form.status.errors %}
                        <div class="text-danger small mt-1">{{ form.status.errors }}</div>
                        {% endif %}
                    </div>

                    <div class="mb-3">
                        <label for="{{ form.price.id_for_label }}" class="form-label">
                            Price <span class="text-danger">*</span>
                        </label>
                        <div class="input-group">
                            <span class="input-group-text">$</span>
                            {{ form.price }}
                        </div>
                        {% if form.price.errors %}
                        <div class="text-danger small mt-1">{{ form.price.errors }}</div>
                        {% endif %}
                    </div>

                    <div class="mb-3">
                        <label for="{{ form.graveyard.id_for_label }}" class="form-label">
                            Graveyard <span class="text-danger">*</span>
                        </label>
                        {{ form.graveyard }}
                        {% if form.graveyard.errors %}
                        <div class="text-danger small mt-1">{{ form.graveyard.errors }}</div>
                        {% endif %}
                    </div>

                    <div class="d-grid gap-2 d-md-flex justify-content-md-end mt-4">
                        <a href="{% url 'gravestand_list' %}" class="btn btn-secondary">
                            <i class="bi bi-x-circle"></i> Cancel
                        </a>
                        <button type="submit" class="btn btn-primary">
                            <i class="bi bi-check-circle"></i> {% if object %}Update{% else %}Create{% endif %}
                        </button>
                    </div>
                </form>
            </div>
        </div>
    </div>

    <div class="col-md-4">
        <div class="card bg-light">
            <div class="card-body">
                <h6><i class="bi bi-info-circle"></i> Information</h6>
                <ul class="small mb-0">
                    <li>Stand number must be unique</li>
                    <li>Use consistent section naming (e.g., Section A, Section B)</li>
                    <li>Price should include all base fees</li>
                    <li>Status will auto-update when assigned to deceased</li>
                </ul>
            </div>
        </div>
    </div>
</div>
{% endblock %}
```

---

## 4. DELETE CONFIRMATION TEMPLATE

```django
{% extends 'records/base_enhanced.html' %}

{% block title %}Delete Grave Stand - Cemetery System{% endblock %}

{% block content %}
<div class="d-flex justify-content-between flex-wrap flex-md-nowrap align-items-center pt-3 pb-2 mb-3 border-bottom">
    <h1 class="h2"><i class="bi bi-exclamation-triangle text-danger"></i> Delete Grave Stand</h1>
</div>

<div class="row justify-content-center">
    <div class="col-md-6">
        <div class="card border-danger">
            <div class="card-header bg-danger text-white">
                <h5 class="mb-0">Confirm Deletion</h5>
            </div>
            <div class="card-body">
                <p class="mb-3">Are you sure you want to delete this grave stand?</p>

                <div class="alert alert-warning">
                    <strong><i class="bi bi-grid-3x3"></i> {{ object.stand_number }}</strong><br>
                    Section: {{ object.section }}<br>
                    Status: {{ object.get_status_display }}<br>
                    Price: ${{ object.price }}
                </div>

                {% if object.status == 'occupied' %}
                <div class="alert alert-danger">
                    <i class="bi bi-exclamation-triangle"></i>
                    <strong>Warning:</strong> This grave stand is currently occupied!
                </div>
                {% endif %}

                <form method="post">
                    {% csrf_token %}
                    <div class="d-grid gap-2 d-md-flex justify-content-md-end">
                        <a href="{% url 'gravestand_detail' object.pk %}" class="btn btn-secondary">
                            <i class="bi bi-x-circle"></i> Cancel
                        </a>
                        <button type="submit" class="btn btn-danger">
                            <i class="bi bi-trash"></i> Yes, Delete
                        </button>
                    </div>
                </form>
            </div>
        </div>
    </div>
</div>
{% endblock %}
```

---

## 5. PRINTABLE INVOICE TEMPLATE (invoice_print.html)

```django
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Invoice {{ invoice.invoice_number }}</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <style>
        @media print {
            .no-print { display: none; }
        }
        body { padding: 20px; }
        .invoice-header { border-bottom: 2px solid #333; padding-bottom: 20px; margin-bottom: 20px; }
        .invoice-footer { border-top: 2px solid #333; padding-top: 20px; margin-top: 20px; }
    </style>
</head>
<body>
    <div class="container">
        <!-- Print Button -->
        <div class="no-print mb-3">
            <button onclick="window.print()" class="btn btn-primary">
                <i class="bi bi-printer"></i> Print
            </button>
            <a href="{% url 'invoice_detail' invoice.pk %}" class="btn btn-secondary">
                <i class="bi bi-arrow-left"></i> Back
            </a>
        </div>

        <!-- Invoice Header -->
        <div class="invoice-header">
            <div class="row">
                <div class="col-6">
                    <h2>{{ company_name }}</h2>
                    <p>
                        {{ company_address }}<br>
                        Phone: {{ company_phone }}<br>
                        Email: {{ company_email }}
                    </p>
                </div>
                <div class="col-6 text-end">
                    <h1>INVOICE</h1>
                    <p class="mb-1"><strong>Invoice #:</strong> {{ invoice.invoice_number }}</p>
                    <p class="mb-1"><strong>Date:</strong> {{ invoice.created_at|date:"M d, Y" }}</p>
                    <p class="mb-1"><strong>Due Date:</strong> {{ invoice.due_date|date:"M d, Y" }}</p>
                    <p>
                        <span class="badge bg-{{ invoice.status }}">
                            {{ invoice.get_status_display }}
                        </span>
                    </p>
                </div>
            </div>
        </div>

        <!-- Bill To -->
        <div class="row mb-4">
            <div class="col-6">
                <h5>Bill To:</h5>
                <p>
                    <strong>{{ invoice.informant.name }}</strong><br>
                    {{ invoice.informant.relation }}<br>
                    {{ invoice.informant.contact }}<br>
                    {% if invoice.informant.address %}{{ invoice.informant.address }}{% endif %}
                </p>
            </div>
            {% if invoice.deceased %}
            <div class="col-6">
                <h5>Deceased:</h5>
                <p>
                    <strong>{{ invoice.deceased.name }}</strong><br>
                    ID: {{ invoice.deceased.id_number }}<br>
                    Date of Death: {{ invoice.deceased.date_of_death|date:"M d, Y" }}<br>
                    {% if invoice.deceased.grave_stand %}
                    Grave: {{ invoice.deceased.grave_stand.stand_number }}
                    {% endif %}
                </p>
            </div>
            {% endif %}
        </div>

        <!-- Items -->
        <table class="table table-bordered">
            <thead class="table-light">
                <tr>
                    <th>Description</th>
                    <th class="text-end">Amount</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td>Base Amount</td>
                    <td class="text-end">${{ invoice.amount|floatformat:2 }}</td>
                </tr>
                {% if invoice.additional_fees > 0 %}
                <tr>
                    <td>Additional Fees</td>
                    <td class="text-end">${{ invoice.additional_fees|floatformat:2 }}</td>
                </tr>
                {% endif %}
                {% if invoice.tax > 0 %}
                <tr>
                    <td>Tax</td>
                    <td class="text-end">${{ invoice.tax|floatformat:2 }}</td>
                </tr>
                {% endif %}
            </tbody>
            <tfoot class="table-light">
                <tr>
                    <th>Total</th>
                    <th class="text-end">${{ invoice.total_amount|floatformat:2 }}</th>
                </tr>
                <tr>
                    <th>Amount Paid</th>
                    <th class="text-end text-success">${{ invoice.amount_paid|floatformat:2 }}</th>
                </tr>
                <tr>
                    <th>Balance Due</th>
                    <th class="text-end text-danger">${{ invoice.balance|floatformat:2 }}</th>
                </tr>
            </tfoot>
        </table>

        <!-- Transactions -->
        {% if transactions %}
        <h5 class="mt-4">Payment History</h5>
        <table class="table table-sm">
            <thead>
                <tr>
                    <th>Date</th>
                    <th>Transaction #</th>
                    <th>Method</th>
                    <th>Reference</th>
                    <th class="text-end">Amount</th>
                </tr>
            </thead>
            <tbody>
                {% for txn in transactions %}
                <tr>
                    <td>{{ txn.transaction_date|date:"M d, Y" }}</td>
                    <td>{{ txn.transaction_number }}</td>
                    <td>{{ txn.get_payment_method_display }}</td>
                    <td>{{ txn.reference_number|default:"-" }}</td>
                    <td class="text-end">${{ txn.amount|floatformat:2 }}</td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
        {% endif %}

        <!-- Notes -->
        {% if invoice.notes %}
        <div class="mt-4">
            <h6>Notes:</h6>
            <p>{{ invoice.notes|linebreaks }}</p>
        </div>
        {% endif %}

        <!-- Footer -->
        <div class="invoice-footer text-center">
            <p class="text-muted small mb-0">Thank you for your business</p>
        </div>
    </div>
</body>
</html>
```

---

## Template Naming Convention

For each model, use this naming pattern:

**List View**: `[model_name]_list.html`
- Example: `gravestand_list.html`, `deceased_list.html`, `invoice_list.html`

**Detail View**: `[model_name]_detail.html`
- Example: `gravestand_detail.html`, `deceased_detail.html`, `invoice_detail.html`

**Form View** (Create/Update): `[model_name]_form.html`
- Example: `gravestand_form.html`, `deceased_form.html`, `invoice_form.html`

**Delete Confirmation**: `[model_name]_confirm_delete.html`
- Example: `gravestand_confirm_delete.html`

**Print Views**: `[model_name]_print.html`
- Example: `invoice_print.html`, `transaction_receipt.html`

---

## Common Bootstrap Components

### Badges for Status
```django
{% if status == 'available' %}
<span class="badge bg-success">Available</span>
{% elif status == 'occupied' %}
<span class="badge bg-danger">Occupied</span>
{% elif status == 'pending' %}
<span class="badge bg-warning">Pending</span>
{% elif status == 'paid' %}
<span class="badge bg-success">Paid</span>
{% endif %}
```

### Alert Messages
```django
<div class="alert alert-success alert-dismissible fade show">
    <i class="bi bi-check-circle"></i> Success message
    <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
</div>
```

### Action Buttons
```django
<a href="{% url 'detail' object.pk %}" class="btn btn-sm btn-info">
    <i class="bi bi-eye"></i> View
</a>
<a href="{% url 'update' object.pk %}" class="btn btn-sm btn-warning">
    <i class="bi bi-pencil"></i> Edit
</a>
<a href="{% url 'delete' object.pk %}" class="btn btn-sm btn-danger">
    <i class="bi bi-trash"></i> Delete
</a>
```

---

## Bootstrap Icons Reference

Commonly used icons in this system:
- `bi-grid-3x3` - Grave stands
- `bi-people` - Deceased/Informants
- `bi-person-badge` - Informant
- `bi-file-earmark-text` - Quotes
- `bi-receipt` - Invoices
- `bi-currency-dollar` - Transactions
- `bi-speedometer2` - Dashboard
- `bi-search` - Search
- `bi-upload` - Upload
- `bi-link-45deg` - Assign
- `bi-check-circle` - Success/Completed
- `bi-x-circle` - Error/Cancelled
- `bi-exclamation-triangle` - Warning
- `bi-info-circle` - Information

Full icon list: https://icons.getbootstrap.com/

---

## Customization Tips

1. **Change Colors**: Edit the card classes in templates:
   - `bg-primary` - Blue
   - `bg-success` - Green
   - `bg-danger` - Red
   - `bg-warning` - Yellow
   - `bg-info` - Cyan
   - `bg-dark` - Black

2. **Add Custom CSS**: Create `static/css/custom.css` and include in base template:
```django
{% load static %}
<link rel="stylesheet" href="{% static 'css/custom.css' %}">
```

3. **Modify Sidebar**: Edit `base_enhanced.html` nav section

4. **Add Company Logo**: Place logo in `static/images/` and add to base template

---

Use these examples as templates for creating the remaining views!