# Implementation Notes: Line Items & Stepper Workflow

## Completed Changes

### 1. Database Models (`records/models.py`)
- ✅ Added `QuoteLineItem` model with fields: description, quantity, unit_price
- ✅ Added `InvoiceLineItem` model with fields: description, quantity, unit_price
- ✅ Updated `Quote.total_amount` property to include line items
- ✅ Updated `Invoice.total_amount` property to include line items
- ✅ Added `subtotal` properties to both models
- ✅ Created and applied migration `0004_invoicelineitem_quotelineitem.py`

### 2. Forms (`records/forms.py`)
- ✅ Updated imports to include QuoteLineItem and InvoiceLineItem
- ✅ Created `QuoteLineItemForm` with Bootstrap styling
- ✅ Created `InvoiceLineItemForm` with Bootstrap styling
- ✅ Created `QuoteLineItemFormSet` with 3 extra forms
- ✅ Created `InvoiceLineItemFormSet` with 3 extra forms
- ✅ Updated `InvoiceForm` to filter only accepted quotes without invoices
- ✅ Made amount field readonly in InvoiceForm (auto-populated from quote)
- ✅ Added custom label display for quote dropdown showing number, client, amount, grave stand

### 3. Views (`records/views.py`)
- ✅ Updated imports to include formsets
- ✅ Updated `QuoteCreateView.get_context_data()` to include line_items formset
- ✅ Updated `QuoteCreateView.form_valid()` to save line items
- ✅ Updated `QuoteUpdateView.get_context_data()` to include line_items formset
- ✅ Updated `QuoteUpdateView.form_valid()` to save line items

## Remaining Tasks

### 1. Update Invoice Views
Need to update `InvoiceCreateView` and `InvoiceUpdateView` similar to Quote views:

```python
class InvoiceCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.POST:
            context['line_items'] = InvoiceLineItemFormSet(self.request.POST)
        else:
            context['line_items'] = InvoiceLineItemFormSet()
        return context

    def form_valid(self, form):
        context = self.get_context_data()
        line_items = context['line_items']

        form.instance.created_by = self.request.user

        # If quote selected, copy line items from quote
        if form.instance.quote:
            form.instance.amount = form.instance.quote.subtotal

        self.object = form.save()

        # Save line items
        if line_items.is_valid():
            line_items.instance = self.object
            line_items.save()

        # If from quote, copy quote line items
        if form.instance.quote:
            for quote_item in form.instance.quote.line_items.all():
                InvoiceLineItem.objects.create(
                    invoice=self.object,
                    description=quote_item.description,
                    quantity=quote_item.quantity,
                    unit_price=quote_item.unit_price
                )

        messages.success(self.request, f'Invoice {self.object.invoice_number} created successfully!')
        return redirect(self.success_url)
```

### 2. Update Quote Template (`records/templates/records/quote_form.html`)

Add line items section before the submit button:

```html
<div class="card mb-4">
    <div class="card-header bg-white">
        <h5 class="mb-0">Line Items (Optional)</h5>
    </div>
    <div class="card-body">
        {{ line_items.management_form }}
        <div id="line-items-container">
            {% for form in line_items %}
            <div class="row line-item-row mb-3">
                <div class="col-md-5">
                    <label class="form-label">Description</label>
                    {{ form.description }}
                </div>
                <div class="col-md-2">
                    <label class="form-label">Quantity</label>
                    {{ form.quantity }}
                </div>
                <div class="col-md-3">
                    <label class="form-label">Unit Price</label>
                    <div class="input-group">
                        <span class="input-group-text">$</span>
                        {{ form.unit_price }}
                    </div>
                </div>
                <div class="col-md-2">
                    <label class="form-label">Total</label>
                    <input type="text" class="form-control item-total" readonly value="0.00">
                </div>
                {{ form.DELETE }}
            </div>
            {% endfor %}
        </div>

        <div class="row mt-3">
            <div class="col-md-12">
                <strong>Line Items Total: <span id="line-items-total">$0.00</span></strong>
            </div>
        </div>
    </div>
</div>

<script>
// Calculate line item totals
function calculateLineItemTotal(row) {
    const qty = parseFloat(row.find('input[name$="-quantity"]').val()) || 0;
    const price = parseFloat(row.find('input[name$="-unit_price"]').val()) || 0;
    const total = qty * price;
    row.find('.item-total').val(total.toFixed(2));
    calculateGrandTotal();
}

function calculateGrandTotal() {
    let lineItemsTotal = 0;
    $('.line-item-row').each(function() {
        const deleteChecked = $(this).find('input[name$="-DELETE"]').is(':checked');
        if (!deleteChecked) {
            const qty = parseFloat($(this).find('input[name$="-quantity"]').val()) || 0;
            const price = parseFloat($(this).find('input[name$="-unit_price"]').val()) || 0;
            lineItemsTotal += (qty * price);
        }
    });
    $('#line-items-total').text('$' + lineItemsTotal.toFixed(2));
}

$(document).ready(function() {
    // Initial calculation
    $('.line-item-row').each(function() {
        calculateLineItemTotal($(this));
    });

    // Recalculate on input change
    $(document).on('input', 'input[name$="-quantity"], input[name$="-unit_price"]', function() {
        calculateLineItemTotal($(this).closest('.line-item-row'));
    });

    // Recalculate on delete
    $(document).on('change', 'input[name$="-DELETE"]', function() {
        calculateGrandTotal();
    });
});
</script>
```

### 3. Update Invoice Template

Similar to quote template, add line items section.

### 4. Add JavaScript for Quote Selection in Invoice Form

```html
<script>
document.addEventListener('DOMContentLoaded', function() {
    const quoteSelect = document.getElementById('id_quote');
    const informantSelect = document.getElementById('id_informant');
    const amountInput = document.getElementById('id_amount');

    if (quoteSelect) {
        quoteSelect.addEventListener('change', function() {
            const selectedOption = this.options[this.selectedIndex];
            if (selectedOption && selectedOption.value) {
                // Extract information from option text
                // Format: "QT-number - Client Name | $amount | Stand"
                const optionText = selectedOption.text;
                const amountMatch = optionText.match(/\$(\d+\.?\d*)/);
                if (amountMatch) {
                    amountInput.value = amountMatch[1];
                }

                // Get the informant ID from the quote's data attribute (need to add this)
                // For now, the informant should be set by the form's __init__ method
            }
        });
    }
});
</script>
```

### 5. Stepper Workflow Implementation

Create a new template `records/templates/records/stepper_workflow.html`:

```html
{% extends 'records/base_enhanced.html' %}

{% block title %}New Client Workflow{% endblock %}

{% block content %}
<div class="container-fluid mt-4">
    <h1 class="mb-4">New Client Workflow</h1>

    <!-- Stepper Navigation -->
    <div class="stepper-wrapper mb-4">
        <div class="stepper-item {% if step == 1 %}active{% elif step > 1 %}completed{% endif %}">
            <div class="step-counter">1</div>
            <div class="step-name">Informant</div>
        </div>
        <div class="stepper-item {% if step == 2 %}active{% elif step > 2 %}completed{% endif %}">
            <div class="step-counter">2</div>
            <div class="step-name">Deceased</div>
        </div>
        <div class="stepper-item {% if step == 3 %}active{% elif step > 3 %}completed{% endif %}">
            <div class="step-counter">3</div>
            <div class="step-name">Quote</div>
        </div>
        <div class="stepper-item {% if step == 4 %}active{% elif step > 4 %}completed{% endif %}">
            <div class="step-counter">4</div>
            <div class="step-name">Invoice</div>
        </div>
        <div class="stepper-item {% if step == 5 %}active{% endif %}">
            <div class="step-counter">5</div>
            <div class="step-name">Complete</div>
        </div>
    </div>

    <!-- Step Content -->
    <div class="card">
        <div class="card-body">
            {% if step == 1 %}
                <!-- Informant Form -->
                <h3>Step 1: Create Informant</h3>
                <form method="post">
                    {% csrf_token %}
                    {{ form.as_p }}
                    <button type="submit" class="btn btn-primary">Next: Add Deceased</button>
                </form>
            {% elif step == 2 %}
                <!-- Deceased Form -->
                <h3>Step 2: Add Deceased Information</h3>
                <form method="post">
                    {% csrf_token %}
                    {{ form.as_p }}
                    <button type="submit" class="btn btn-primary">Next: Create Quote</button>
                    <a href="{% url 'stepper_workflow' %}?step=1&informant={{ informant.id }}" class="btn btn-secondary">Back</a>
                </form>
            {% elif step == 3 %}
                <!-- Quote Form -->
                <h3>Step 3: Generate Quote</h3>
                <form method="post">
                    {% csrf_token %}
                    {{ form.as_p }}
                    <button type="submit" class="btn btn-primary">Next: Create Invoice</button>
                    <a href="{% url 'stepper_workflow' %}?step=2&informant={{ informant.id }}&deceased={{ deceased.id }}" class="btn btn-secondary">Back</a>
                </form>
            {% elif step == 4 %}
                <!-- Invoice Form -->
                <h3>Step 4: Create Invoice</h3>
                <form method="post">
                    {% csrf_token %}
                    {{ form.as_p }}
                    <button type="submit" class="btn btn-primary">Complete Workflow</button>
                    <a href="{% url 'stepper_workflow' %}?step=3&quote={{ quote.id }}" class="btn btn-secondary">Back</a>
                </form>
            {% elif step == 5 %}
                <!-- Completion -->
                <h3>Workflow Complete!</h3>
                <div class="alert alert-success">
                    <h4>Successfully Created:</h4>
                    <ul>
                        <li>Informant: {{ informant.name }}</li>
                        <li>Deceased: {{ deceased.name }}</li>
                        <li>Quote: {{ quote.quote_number }}</li>
                        <li>Invoice: {{ invoice.invoice_number }}</li>
                    </ul>
                </div>
                <a href="{% url 'dashboard' %}" class="btn btn-primary">Go to Dashboard</a>
                <a href="{% url 'stepper_workflow' %}" class="btn btn-secondary">Start New Workflow</a>
            {% endif %}
        </div>
    </div>
</div>

<style>
.stepper-wrapper {
    display: flex;
    justify-content: space-between;
    margin-bottom: 50px;
}

.stepper-item {
    position: relative;
    display: flex;
    flex-direction: column;
    align-items: center;
    flex: 1;
}

.stepper-item:not(:first-child):before {
    content: "";
    position: absolute;
    top: 20px;
    left: -50%;
    width: 100%;
    height: 2px;
    background-color: #ddd;
}

.stepper-item.completed:not(:first-child):before {
    background-color: #4CAF50;
}

.stepper-item.active:not(:first-child):before {
    background-color: #2196F3;
}

.step-counter {
    width: 40px;
    height: 40px;
    border-radius: 50%;
    background-color: #ddd;
    color: white;
    display: flex;
    justify-content: center;
    align-items: center;
    margin-bottom: 10px;
    font-weight: bold;
    z-index: 1;
}

.stepper-item.completed .step-counter {
    background-color: #4CAF50;
}

.stepper-item.active .step-counter {
    background-color: #2196F3;
}

.step-name {
    text-align: center;
    font-size: 14px;
}
</style>
{% endblock %}
```

### 6. Create Stepper Workflow View

Add to `records/views.py`:

```python
@login_required
def stepper_workflow(request):
    """Multi-step workflow for creating informant -> deceased -> quote -> invoice"""
    step = int(request.GET.get('step', 1))
    context = {'step': step}

    if step == 1:
        # Step 1: Create Informant
        if request.method == 'POST':
            form = InformantForm(request.POST)
            if form.is_valid():
                informant = form.save()
                return redirect(f'?step=2&informant={informant.id}')
        else:
            form = InformantForm()
        context['form'] = form

    elif step == 2:
        # Step 2: Create Deceased
        informant_id = request.GET.get('informant')
        informant = get_object_or_404(Informant, pk=informant_id)
        context['informant'] = informant

        if request.method == 'POST':
            form = DeceasedForm(request.POST)
            if form.is_valid():
                deceased = form.save(commit=False)
                deceased.informant = informant
                deceased.save()
                return redirect(f'?step=3&informant={informant.id}&deceased={deceased.id}')
        else:
            form = DeceasedForm(initial={'informant': informant})
        context['form'] = form

    elif step == 3:
        # Step 3: Create Quote
        informant_id = request.GET.get('informant')
        deceased_id = request.GET.get('deceased')
        informant = get_object_or_404(Informant, pk=informant_id)
        deceased = get_object_or_404(Deceased, pk=deceased_id)
        context['informant'] = informant
        context['deceased'] = deceased

        if request.method == 'POST':
            form = QuoteForm(request.POST)
            if form.is_valid():
                quote = form.save(commit=False)
                quote.informant = informant
                quote.created_by = request.user
                quote.save()
                return redirect(f'?step=4&informant={informant.id}&deceased={deceased.id}&quote={quote.id}')
        else:
            form = QuoteForm(initial={'informant': informant, 'grave_stand': deceased.grave_stand})
        context['form'] = form

    elif step == 4:
        # Step 4: Create Invoice
        quote_id = request.GET.get('quote')
        quote = get_object_or_404(Quote, pk=quote_id)
        context['informant'] = quote.informant
        context['quote'] = quote

        if request.method == 'POST':
            form = InvoiceForm(request.POST)
            if form.is_valid():
                invoice = form.save(commit=False)
                invoice.quote = quote
                invoice.informant = quote.informant
                invoice.created_by = request.user
                invoice.save()
                return redirect(f'?step=5&invoice={invoice.id}')
        else:
            form = InvoiceForm(initial={'quote': quote, 'informant': quote.informant})
        context['form'] = form

    elif step == 5:
        # Step 5: Complete
        invoice_id = request.GET.get('invoice')
        invoice = get_object_or_404(Invoice, pk=invoice_id)
        context['invoice'] = invoice
        context['quote'] = invoice.quote
        context['informant'] = invoice.informant
        context['deceased'] = invoice.deceased

    return render(request, 'records/stepper_workflow.html', context)
```

### 7. Add URL Pattern

Add to `records/urls.py`:

```python
path('workflow/', views.stepper_workflow, name='stepper_workflow'),
```

## Testing Checklist

- [ ] Create quote with line items
- [ ] Edit quote and modify line items
- [ ] Verify quote total includes line items
- [ ] Create invoice from accepted quote
- [ ] Verify invoice copies quote line items
- [ ] Create invoice with its own line items
- [ ] Verify invoice total includes line items
- [ ] Test stepper workflow step 1 (informant)
- [ ] Test stepper workflow step 2 (deceased)
- [ ] Test stepper workflow step 3 (quote)
- [ ] Test stepper workflow step 4 (invoice)
- [ ] Test stepper workflow navigation (back/forward)
- [ ] Test stepper workflow completion

## Database Changes Summary

New tables:
- `records_quotelineitem` (id, quote_id, description, quantity, unit_price)
- `records_invoicelineitem` (id, invoice_id, description, quantity, unit_price)

Modified calculations:
- Quote.total_amount now includes line_items_total
- Invoice.total_amount now includes line_items_total
- Added subtotal properties to both models
