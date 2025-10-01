import csv
import openpyxl
from io import TextIOWrapper
from datetime import datetime, timedelta
from decimal import Decimal

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.http import HttpResponse, JsonResponse
from django.db.models import Count, Sum, Q, F
from django.utils.timezone import now
from django.utils import timezone
from django.core.paginator import Paginator
from django.template.loader import render_to_string

from .models import (
    Deceased, SearchLog, Graveyard, Activity, GraveStand,
    Informant, Quote, Invoice, Transaction
)
from .forms import (
    GraveStandForm, DeceasedForm, InformantForm, ActivityForm,
    QuoteForm, InvoiceForm, TransactionForm, GraveAssignmentForm,
    BulkUploadForm, GraveyardForm, QuoteLineItemFormSet, InvoiceLineItemFormSet
)


# ============= DASHBOARD & ANALYTICS =============

def landing_page(request):
    """Landing page for non-authenticated users"""
    if request.user.is_authenticated:
        return redirect('enhanced_dashboard')
    return render(request, 'records/landing.html')


@login_required
def enhanced_dashboard(request):
    """Enhanced dashboard with comprehensive analytics"""
    # Grave statistics
    total_graves = GraveStand.objects.count()
    available_graves = GraveStand.objects.filter(status='available').count()
    occupied_graves = GraveStand.objects.filter(status='occupied').count()
    reserved_graves = GraveStand.objects.filter(status='reserved').count()

    # Deceased statistics
    total_deceased = Deceased.objects.count()
    deceased_this_month = Deceased.objects.filter(
        date_of_death__year=now().year,
        date_of_death__month=now().month
    ).count()
    deceased_this_year = Deceased.objects.filter(
        date_of_death__year=now().year
    ).count()

    # Financial statistics
    total_invoices = Invoice.objects.count()
    pending_invoices = Invoice.objects.filter(status='pending').count()
    overdue_invoices = Invoice.objects.filter(status='overdue').count()

    total_revenue = Invoice.objects.filter(status='paid').aggregate(
        total=Sum(F('amount') + F('additional_fees') + F('tax'))
    )['total'] or 0

    outstanding_amount = Invoice.objects.filter(
        Q(status='pending') | Q(status='overdue')
    ).aggregate(
        total=Sum(F('amount') + F('additional_fees') + F('tax'))
    )['total'] or 0

    # Recent activities
    recent_searches = SearchLog.objects.order_by('-timestamp')[:5]
    recent_deceased = Deceased.objects.select_related('graveyard', 'grave_stand').order_by('-created_at')[:5]
    recent_transactions = Transaction.objects.select_related('invoice', 'invoice__informant').order_by('-transaction_date')[:5]

    # Deaths by month (last 12 months)
    deaths_by_month = []
    for i in range(11, -1, -1):
        month_date = now().date() - timedelta(days=30*i)
        count = Deceased.objects.filter(
            date_of_death__year=month_date.year,
            date_of_death__month=month_date.month
        ).count()
        deaths_by_month.append({
            'month': month_date.strftime('%b %Y'),
            'count': count
        })

    context = {
        'total_graves': total_graves,
        'available_graves': available_graves,
        'occupied_graves': occupied_graves,
        'reserved_graves': reserved_graves,
        'total_deceased': total_deceased,
        'deceased_this_month': deceased_this_month,
        'deceased_this_year': deceased_this_year,
        'total_invoices': total_invoices,
        'pending_invoices': pending_invoices,
        'overdue_invoices': overdue_invoices,
        'total_revenue': total_revenue,
        'outstanding_amount': outstanding_amount,
        'recent_searches': recent_searches,
        'recent_deceased': recent_deceased,
        'recent_transactions': recent_transactions,
        'deaths_by_month': deaths_by_month,
        'deaths_by_month_labels': [d['month'] for d in deaths_by_month],
        'deaths_by_month_data': [d['count'] for d in deaths_by_month],
    }

    return render(request, 'records/enhanced_dashboard.html', context)


# ============= GRAVE STAND CRUD =============

class GraveStandListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    model = GraveStand
    template_name = 'records/gravestand_list.html'
    context_object_name = 'gravestands'
    paginate_by = 20
    permission_required = 'records.view_gravestand'

    def get_queryset(self):
        queryset = GraveStand.objects.select_related('graveyard').all()

        # Filter by status
        status = self.request.GET.get('status')
        if status:
            queryset = queryset.filter(status=status)

        # Filter by section
        section = self.request.GET.get('section')
        if section:
            queryset = queryset.filter(section__icontains=section)

        # Search by stand number
        search = self.request.GET.get('search')
        if search:
            queryset = queryset.filter(stand_number__icontains=search)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['status_choices'] = GraveStand.STATUS_CHOICES
        context['sections'] = GraveStand.objects.values_list('section', flat=True).distinct()
        return context


class GraveStandDetailView(LoginRequiredMixin, PermissionRequiredMixin, DetailView):
    model = GraveStand
    template_name = 'records/gravestand_detail.html'
    context_object_name = 'gravestand'
    permission_required = 'records.view_gravestand'


class GraveStandCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = GraveStand
    form_class = GraveStandForm
    template_name = 'records/gravestand_form.html'
    success_url = reverse_lazy('gravestand_list')
    permission_required = 'records.add_gravestand'

    def form_valid(self, form):
        messages.success(self.request, 'Grave stand created successfully!')
        return super().form_valid(form)


class GraveStandUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    model = GraveStand
    form_class = GraveStandForm
    template_name = 'records/gravestand_form.html'
    success_url = reverse_lazy('gravestand_list')
    permission_required = 'records.change_gravestand'

    def form_valid(self, form):
        messages.success(self.request, 'Grave stand updated successfully!')
        return super().form_valid(form)


class GraveStandDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    model = GraveStand
    template_name = 'records/gravestand_confirm_delete.html'
    success_url = reverse_lazy('gravestand_list')
    permission_required = 'records.delete_gravestand'

    def delete(self, request, *args, **kwargs):
        messages.success(self.request, 'Grave stand deleted successfully!')
        return super().delete(request, *args, **kwargs)


# ============= INFORMANT CRUD =============

class InformantListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    model = Informant
    template_name = 'records/informant_list.html'
    context_object_name = 'informants'
    paginate_by = 20
    permission_required = 'records.view_informant'

    def get_queryset(self):
        queryset = Informant.objects.all()
        search = self.request.GET.get('search')
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) |
                Q(contact__icontains=search) |
                Q(id_number__icontains=search)
            )
        return queryset


class InformantCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = Informant
    form_class = InformantForm
    template_name = 'records/informant_form.html'
    success_url = reverse_lazy('informant_list')
    permission_required = 'records.add_informant'

    def form_valid(self, form):
        messages.success(self.request, 'Informant created successfully!')
        return super().form_valid(form)


class InformantUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    model = Informant
    form_class = InformantForm
    template_name = 'records/informant_form.html'
    success_url = reverse_lazy('informant_list')
    permission_required = 'records.change_informant'

    def form_valid(self, form):
        messages.success(self.request, 'Informant updated successfully!')
        return super().form_valid(form)


class InformantDetailView(LoginRequiredMixin, PermissionRequiredMixin, DetailView):
    model = Informant
    template_name = 'records/informant_detail.html'
    context_object_name = 'informant'
    permission_required = 'records.view_informant'


# ============= DECEASED CRUD =============

class DeceasedListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    model = Deceased
    template_name = 'records/deceased_list.html'
    context_object_name = 'deceased_list'
    paginate_by = 20
    permission_required = 'records.view_deceased'

    def get_queryset(self):
        queryset = Deceased.objects.select_related('graveyard', 'grave_stand', 'informant').all()
        search = self.request.GET.get('search')
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) |
                Q(id_number__icontains=search)
            )
        return queryset


class DeceasedDetailView(LoginRequiredMixin, PermissionRequiredMixin, DetailView):
    model = Deceased
    template_name = 'records/deceased_detail.html'
    context_object_name = 'deceased'
    permission_required = 'records.view_deceased'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['activities'] = Activity.objects.filter(deceased=self.object)
        context['invoices'] = Invoice.objects.filter(deceased=self.object)
        return context


class DeceasedCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = Deceased
    form_class = DeceasedForm
    template_name = 'records/deceased_form.html'
    success_url = reverse_lazy('deceased_list')
    permission_required = 'records.add_deceased'

    def form_valid(self, form):
        messages.success(self.request, 'Deceased record created successfully!')
        return super().form_valid(form)


class DeceasedUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    model = Deceased
    form_class = DeceasedForm
    template_name = 'records/deceased_form.html'
    success_url = reverse_lazy('deceased_list')
    permission_required = 'records.change_deceased'

    def form_valid(self, form):
        messages.success(self.request, 'Deceased record updated successfully!')
        return super().form_valid(form)


# ============= GRAVE ASSIGNMENT =============

@login_required
@permission_required('records.change_deceased', raise_exception=True)
def assign_grave(request):
    """Assign deceased to available grave stands"""
    if request.method == 'POST':
        form = GraveAssignmentForm(request.POST)
        if form.is_valid():
            deceased = form.save()
            messages.success(
                request,
                f'{deceased.name} has been assigned to grave stand {deceased.grave_stand.stand_number}'
            )
            return redirect('deceased_detail', pk=deceased.pk)
    else:
        form = GraveAssignmentForm()

    context = {
        'form': form,
        'unassigned_deceased': Deceased.objects.filter(grave_stand__isnull=True).count(),
        'available_graves': GraveStand.objects.filter(status='available').count(),
        'total_graveyards': Graveyard.objects.count(),
    }
    return render(request, 'records/assign_grave.html', context)


# ============= BULK UPLOAD =============

@login_required
@permission_required('records.add_deceased', raise_exception=True)
def bulk_upload(request):
    """Bulk upload deceased records via CSV or Excel"""
    if request.method == 'POST':
        form = BulkUploadForm(request.POST, request.FILES)
        if form.is_valid():
            file = request.FILES['file']
            file_extension = file.name.split('.')[-1].lower()

            success_count = 0
            error_count = 0
            errors = []

            try:
                if file_extension == 'csv':
                    # Process CSV
                    decoded = TextIOWrapper(file.file, encoding='utf-8')
                    reader = csv.DictReader(decoded)

                    for row_num, row in enumerate(reader, start=2):
                        try:
                            process_deceased_row(row)
                            success_count += 1
                        except Exception as e:
                            error_count += 1
                            errors.append(f"Row {row_num}: {str(e)}")

                elif file_extension in ['xlsx', 'xls']:
                    # Process Excel
                    wb = openpyxl.load_workbook(file)
                    sheet = wb.active

                    # Get headers from first row
                    headers = [cell.value for cell in sheet[1]]

                    for row_num, row in enumerate(sheet.iter_rows(min_row=2, values_only=True), start=2):
                        try:
                            row_data = dict(zip(headers, row))
                            process_deceased_row(row_data)
                            success_count += 1
                        except Exception as e:
                            error_count += 1
                            errors.append(f"Row {row_num}: {str(e)}")

                # Show results
                if success_count > 0:
                    messages.success(request, f'Successfully imported {success_count} records!')
                if error_count > 0:
                    messages.warning(request, f'{error_count} records failed. See details below.')

                context = {
                    'form': BulkUploadForm(),
                    'success_count': success_count,
                    'error_count': error_count,
                    'errors': errors,
                }
                return render(request, 'records/bulk_upload.html', context)

            except Exception as e:
                messages.error(request, f'File processing error: {str(e)}')
    else:
        form = BulkUploadForm()

    return render(request, 'records/bulk_upload.html', {'form': form})


def process_deceased_row(row):
    """Process a single row from bulk upload"""
    # Validate required fields
    required_fields = ['name', 'id_number', 'date_of_death', 'graveyard_name', 'graveyard_number']
    for field in required_fields:
        if not row.get(field):
            raise ValueError(f"Missing required field: {field}")

    # Get or create graveyard
    graveyard, _ = Graveyard.objects.get_or_create(
        name=row['graveyard_name'],
        number=row['graveyard_number']
    )

    # Get or create informant if provided
    informant = None
    if row.get('informant_name'):
        informant, _ = Informant.objects.get_or_create(
            name=row['informant_name'],
            defaults={
                'contact': row.get('informant_contact', ''),
                'relation': row.get('informant_relation', 'Unknown'),
            }
        )

    # Get grave stand if provided
    grave_stand = None
    if row.get('grave_stand_number'):
        try:
            grave_stand = GraveStand.objects.get(stand_number=row['grave_stand_number'])
            if grave_stand.status == 'occupied':
                raise ValueError(f"Grave stand {grave_stand.stand_number} is already occupied")
        except GraveStand.DoesNotExist:
            raise ValueError(f"Grave stand {row['grave_stand_number']} not found")

    # Parse dates
    date_of_death = parse_date(row['date_of_death'])
    date_of_birth = parse_date(row.get('date_of_birth')) if row.get('date_of_birth') else None
    burial_date = parse_date(row.get('burial_date')) if row.get('burial_date') else None

    # Create deceased record
    Deceased.objects.create(
        name=row['name'],
        id_number=row['id_number'],
        date_of_death=date_of_death,
        date_of_birth=date_of_birth,
        burial_date=burial_date,
        cause_of_death=row.get('cause_of_death', ''),
        graveyard=graveyard,
        grave_stand=grave_stand,
        informant=informant,
    )


def parse_date(date_str):
    """Parse date from various formats"""
    if isinstance(date_str, datetime):
        return date_str.date()

    formats = ['%Y-%m-%d', '%d/%m/%Y', '%m/%d/%Y', '%Y/%m/%d']
    for fmt in formats:
        try:
            return datetime.strptime(str(date_str), fmt).date()
        except:
            continue
    raise ValueError(f"Invalid date format: {date_str}")


# ============= CONTINUE IN NEXT PART =============
# Financial Views - Part 2 of views
# This will be merged into the main views.py



# ============= QUOTE MANAGEMENT =============

class QuoteListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    model = Quote
    template_name = 'records/quote_list.html'
    context_object_name = 'quotes'
    paginate_by = 20
    permission_required = 'records.view_quote'

    def get_queryset(self):
        queryset = Quote.objects.select_related('informant', 'grave_stand').all()
        status = self.request.GET.get('status')
        if status:
            queryset = queryset.filter(status=status)
        return queryset.order_by('-created_at')


class QuoteDetailView(LoginRequiredMixin, PermissionRequiredMixin, DetailView):
    model = Quote
    template_name = 'records/quote_detail.html'
    context_object_name = 'quote'
    permission_required = 'records.view_quote'


class QuoteCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = Quote
    form_class = QuoteForm
    template_name = 'records/quote_form.html'
    success_url = reverse_lazy('quote_list')
    permission_required = 'records.add_quote'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.POST:
            context['line_items'] = QuoteLineItemFormSet(self.request.POST)
        else:
            context['line_items'] = QuoteLineItemFormSet()
        return context

    def form_valid(self, form):
        context = self.get_context_data()
        line_items = context['line_items']

        form.instance.created_by = self.request.user

        # Auto-populate amount from grave stand price if not already set
        if form.instance.grave_stand and not form.cleaned_data.get('amount'):
            form.instance.amount = form.instance.grave_stand.price

        # Set valid_until to 30 days from now if not set
        if not form.instance.valid_until:
            form.instance.valid_until = timezone.now().date() + timedelta(days=30)

        # Save quote first
        self.object = form.save()

        # Save line items
        if line_items.is_valid():
            line_items.instance = self.object
            line_items.save()

        messages.success(self.request, f'Quote {self.object.quote_number} created successfully!')
        return redirect(self.success_url)


class QuoteUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    model = Quote
    form_class = QuoteForm
    template_name = 'records/quote_form.html'
    success_url = reverse_lazy('quote_list')
    permission_required = 'records.change_quote'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.POST:
            context['line_items'] = QuoteLineItemFormSet(self.request.POST, instance=self.object)
        else:
            context['line_items'] = QuoteLineItemFormSet(instance=self.object)
        return context

    def form_valid(self, form):
        context = self.get_context_data()
        line_items = context['line_items']

        # Save quote
        self.object = form.save()

        # Save line items
        if line_items.is_valid():
            line_items.instance = self.object
            line_items.save()

        messages.success(self.request, 'Quote updated successfully!')
        return redirect(self.success_url)


@login_required
@permission_required('records.add_invoice', raise_exception=True)
def convert_quote_to_invoice(request, pk):
    """Convert an accepted quote to an invoice"""
    quote = get_object_or_404(Quote, pk=pk)

    if quote.status != 'accepted':
        messages.error(request, 'Only accepted quotes can be converted to invoices!')
        return redirect('quote_detail', pk=pk)

    if hasattr(quote, 'invoice'):
        messages.warning(request, 'This quote has already been converted to an invoice!')
        return redirect('invoice_detail', pk=quote.invoice.pk)

    # Create invoice from quote
    invoice = Invoice.objects.create(
        quote=quote,
        informant=quote.informant,
        amount=quote.amount,
        additional_fees=quote.additional_fees,
        due_date=timezone.now().date() + timedelta(days=30),
        created_by=request.user,
    )

    messages.success(request, f'Invoice {invoice.invoice_number} created from quote!')
    return redirect('invoice_detail', pk=invoice.pk)


# ============= INVOICE MANAGEMENT =============

class InvoiceListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    model = Invoice
    template_name = 'records/invoice_list.html'
    context_object_name = 'invoices'
    paginate_by = 20
    permission_required = 'records.view_invoice'

    def get_queryset(self):
        queryset = Invoice.objects.select_related('informant', 'deceased').all()
        status = self.request.GET.get('status')
        if status:
            queryset = queryset.filter(status=status)
        return queryset.order_by('-created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Calculate totals
        context['total_outstanding'] = Invoice.objects.filter(
            status__in=['pending', 'overdue']
        ).aggregate(
            total=Sum(F('amount') + F('additional_fees') + F('tax'))
        )['total'] or 0
        return context


class InvoiceDetailView(LoginRequiredMixin, PermissionRequiredMixin, DetailView):
    model = Invoice
    template_name = 'records/invoice_detail.html'
    context_object_name = 'invoice'
    permission_required = 'records.view_invoice'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['transactions'] = Transaction.objects.filter(invoice=self.object).order_by('-transaction_date')
        return context


class InvoiceCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = Invoice
    form_class = InvoiceForm
    template_name = 'records/invoice_form.html'
    success_url = reverse_lazy('invoice_list')
    permission_required = 'records.add_invoice'

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        messages.success(self.request, f'Invoice {form.instance.invoice_number} created successfully!')
        return super().form_valid(form)


class InvoiceUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    model = Invoice
    form_class = InvoiceForm
    template_name = 'records/invoice_form.html'
    success_url = reverse_lazy('invoice_list')
    permission_required = 'records.change_invoice'

    def form_valid(self, form):
        messages.success(self.request, 'Invoice updated successfully!')
        return super().form_valid(form)


@login_required
@permission_required('records.view_invoice', raise_exception=True)
def invoice_print(request, pk):
    """Printable invoice view"""
    invoice = get_object_or_404(Invoice, pk=pk)
    transactions = Transaction.objects.filter(invoice=invoice).order_by('-transaction_date')

    context = {
        'invoice': invoice,
        'transactions': transactions,
        'company_name': 'Cemetery Management System',
        'company_address': 'Your Company Address Here',
        'company_phone': 'Your Phone Number',
        'company_email': 'your@email.com',
    }
    return render(request, 'records/invoice_print.html', context)


# ============= TRANSACTION MANAGEMENT =============

class TransactionListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    model = Transaction
    template_name = 'records/transaction_list.html'
    context_object_name = 'transactions'
    paginate_by = 50
    permission_required = 'records.view_transaction'

    def get_queryset(self):
        queryset = Transaction.objects.select_related('invoice', 'invoice__informant').all()

        # Filter by status
        status = self.request.GET.get('status')
        if status:
            queryset = queryset.filter(status=status)

        # Filter by payment method
        method = self.request.GET.get('method')
        if method:
            queryset = queryset.filter(payment_method=method)

        return queryset.order_by('-transaction_date')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Calculate totals
        context['total_collected'] = Transaction.objects.filter(
            status='completed'
        ).aggregate(total=Sum('amount'))['total'] or 0
        return context


class TransactionCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = Transaction
    form_class = TransactionForm
    template_name = 'records/transaction_form.html'
    success_url = reverse_lazy('transaction_list')
    permission_required = 'records.add_transaction'

    def form_valid(self, form):
        form.instance.processed_by = self.request.user
        messages.success(self.request, f'Transaction {form.instance.transaction_number} recorded successfully!')
        return super().form_valid(form)


class TransactionDetailView(LoginRequiredMixin, PermissionRequiredMixin, DetailView):
    model = Transaction
    template_name = 'records/transaction_detail.html'
    context_object_name = 'transaction'
    permission_required = 'records.view_transaction'


@login_required
@permission_required('records.view_transaction', raise_exception=True)
def transaction_receipt(request, pk):
    """Printable transaction receipt"""
    transaction = get_object_or_404(Transaction, pk=pk)

    context = {
        'transaction': transaction,
        'company_name': 'Cemetery Management System',
        'company_address': 'Your Company Address Here',
        'company_phone': 'Your Phone Number',
        'company_email': 'your@email.com',
    }
    return render(request, 'records/transaction_receipt.html', context)


# ============= REPORTS & EXPORTS =============

@login_required
@permission_required('records.view_invoice', raise_exception=True)
def financial_report(request):
    """Financial reports and summaries"""
    # Get date range from request
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')

    invoices = Invoice.objects.all()
    transactions = Transaction.objects.all()

    if start_date:
        invoices = invoices.filter(created_at__date__gte=start_date)
        transactions = transactions.filter(transaction_date__date__gte=start_date)

    if end_date:
        invoices = invoices.filter(created_at__date__lte=end_date)
        transactions = transactions.filter(transaction_date__date__lte=end_date)

    # Calculate metrics
    total_invoiced = invoices.aggregate(
        total=Sum(F('amount') + F('additional_fees') + F('tax'))
    )['total'] or 0

    total_paid = invoices.filter(status='paid').aggregate(
        total=Sum(F('amount') + F('additional_fees') + F('tax'))
    )['total'] or 0

    total_pending = invoices.filter(status='pending').aggregate(
        total=Sum(F('amount') + F('additional_fees') + F('tax'))
    )['total'] or 0

    total_overdue = invoices.filter(status='overdue').aggregate(
        total=Sum(F('amount') + F('additional_fees') + F('tax'))
    )['total'] or 0

    total_collected = transactions.filter(status='completed').aggregate(
        total=Sum('amount')
    )['total'] or 0

    # Payment method breakdown
    payment_methods = transactions.filter(status='completed').values('payment_method').annotate(
        total=Sum('amount')
    ).order_by('-total')

    context = {
        'total_invoiced': total_invoiced,
        'total_paid': total_paid,
        'total_pending': total_pending,
        'total_overdue': total_overdue,
        'total_collected': total_collected,
        'payment_methods': payment_methods,
        'start_date': start_date,
        'end_date': end_date,
    }

    return render(request, 'records/financial_report.html', context)

# ============= LEGACY VIEWS (from original system) =============

def dashboard(request):
    """Original dashboard view"""
    total_deceased = Deceased.objects.count()
    total_activities = Activity.objects.count()
    recent_searches = SearchLog.objects.order_by('-timestamp')[:5]

    return render(request, 'records/dashboard.html', {
        'total_deceased': total_deceased,
        'total_activities': total_activities,
        'recent_searches': recent_searches
    })


@login_required
@permission_required('records.add_deceased', raise_exception=True)
def upload_csv(request):
    """Original CSV upload view (kept for backward compatibility)"""
    if request.method == 'POST':
        csv_file = request.FILES['file']
        decoded = csv_file.read().decode('utf-8').splitlines()
        reader = csv.DictReader(decoded)
        for row in reader:
            graveyard, _ = Graveyard.objects.get_or_create(
                name=row['graveyard_name'],
                number=row['graveyard_number']
            )
            Deceased.objects.create(
                name=row['name'],
                cause_of_death=row['cause_of_death'],
                date_of_death=row['date_of_death'],
                id_number=row.get('id_number', ''),
                graveyard=graveyard
            )
        return render(request, 'records/upload.html', {'success': True})
    return render(request, 'records/upload.html')


def search_deceased(request):
    """Original search view"""
    query = request.GET.get('name', '')
    results = Deceased.objects.filter(name__icontains=query)
    SearchLog.objects.create(query=query, result_count=results.count())

    paginator = Paginator(results, 10)  # 10 results per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'records/search_results.html', {'page_obj': page_obj, 'query': query})


def log_activity(request):
    """Original activity logging view"""
    if request.method == 'POST':
        deceased_id = request.POST['deceased_id']
        activity_type = request.POST['activity_type']
        activity_date = request.POST['activity_date']
        Activity.objects.create(
            deceased_id=deceased_id,
            activity_type=activity_type,
            activity_date=activity_date
        )
    return render(request, 'records/log_activity.html')


@login_required
@permission_required('records.view_searchlog', raise_exception=True)
def analytics_view(request):
    """Original analytics view"""
    logs = SearchLog.objects.filter(timestamp__year=now().year)
    summary = logs.values('query').annotate(total=Count('id')).order_by('-total')[:10]

    labels = [item['query'] for item in summary]
    data = [item['total'] for item in summary]

    return render(request, 'records/analytics.html', {
        'labels': labels,
        'data': data,
        'summary': summary
    })


def export_search_logs(request):
    """Export search logs to CSV"""
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="search_logs.csv"'

    writer = csv.writer(response)
    writer.writerow(['Query', 'Result Count', 'Timestamp'])

    logs = SearchLog.objects.all().order_by('-timestamp')
    for log in logs:
        writer.writerow([log.query, log.result_count, log.timestamp])

    return response


# ============= USER MANAGEMENT =============

def user_register(request):
    """User self-registration"""
    if request.user.is_authenticated:
        return redirect('enhanced_dashboard')

    if request.method == 'POST':
        from .forms import UserRegistrationForm
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(
                request,
                f'Account created successfully for {user.username}. '
                'Your account is pending activation by an administrator.'
            )
            return redirect('login')
    else:
        from .forms import UserRegistrationForm
        form = UserRegistrationForm()

    return render(request, 'registration/register.html', {'form': form})


@login_required
@permission_required('auth.view_user', raise_exception=True)
def user_list(request):
    """List all users with filtering"""
    from django.contrib.auth.models import User

    users = User.objects.all().prefetch_related('groups')

    # Search
    search = request.GET.get('search', '')
    if search:
        users = users.filter(
            Q(username__icontains=search) |
            Q(first_name__icontains=search) |
            Q(last_name__icontains=search) |
            Q(email__icontains=search)
        )

    # Filter by status
    status = request.GET.get('status', '')
    if status == 'active':
        users = users.filter(is_active=True)
    elif status == 'inactive':
        users = users.filter(is_active=False)

    # Statistics
    total_users = User.objects.count()
    active_users = User.objects.filter(is_active=True).count()
    inactive_users = User.objects.filter(is_active=False).count()
    staff_users = User.objects.filter(is_staff=True).count()

    # Pagination
    paginator = Paginator(users, 20)
    page = request.GET.get('page', 1)
    page_obj = paginator.get_page(page)

    context = {
        'page_obj': page_obj,
        'is_paginated': paginator.num_pages > 1,
        'total_users': total_users,
        'active_users': active_users,
        'inactive_users': inactive_users,
        'staff_users': staff_users,
    }
    return render(request, 'records/user_list.html', context)


@login_required
@permission_required('auth.view_user', raise_exception=True)
def user_detail(request, pk):
    """View user details"""
    from django.contrib.auth.models import User

    user_detail = get_object_or_404(User.objects.prefetch_related('groups', 'user_permissions'), pk=pk)

    context = {
        'user_detail': user_detail,
    }
    return render(request, 'records/user_detail.html', context)


@login_required
@permission_required('auth.add_user', raise_exception=True)
def user_create(request):
    """Create new user (admin only)"""
    from .forms import UserCreateForm

    if request.method == 'POST':
        form = UserCreateForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, f'User {user.username} created successfully.')
            return redirect('user_detail', pk=user.pk)
    else:
        form = UserCreateForm()

    context = {
        'form': form,
        'user_detail': None,
    }
    return render(request, 'records/user_form.html', context)


@login_required
@permission_required('auth.change_user', raise_exception=True)
def user_edit(request, pk):
    """Edit existing user"""
    from django.contrib.auth.models import User
    from .forms import UserEditForm

    user_detail = get_object_or_404(User, pk=pk)

    if request.method == 'POST':
        form = UserEditForm(request.POST, instance=user_detail)
        if form.is_valid():
            user = form.save()
            messages.success(request, f'User {user.username} updated successfully.')
            return redirect('user_detail', pk=user.pk)
    else:
        form = UserEditForm(instance=user_detail)

    context = {
        'form': form,
        'user_detail': user_detail,
    }
    return render(request, 'records/user_form.html', context)


@login_required
@permission_required('auth.change_user', raise_exception=True)
def user_activate(request, pk):
    """Activate a user account"""
    from django.contrib.auth.models import User

    user = get_object_or_404(User, pk=pk)
    user.is_active = True
    user.save()
    messages.success(request, f'User {user.username} has been activated.')
    return redirect('user_detail', pk=user.pk)


@login_required
@permission_required('auth.change_user', raise_exception=True)
def user_deactivate(request, pk):
    """Deactivate a user account"""
    from django.contrib.auth.models import User

    user = get_object_or_404(User, pk=pk)
    user.is_active = False
    user.save()
    messages.success(request, f'User {user.username} has been deactivated.')
    return redirect('user_detail', pk=user.pk)


@login_required
@permission_required('auth.change_user', raise_exception=True)
def user_password_reset(request, pk):
    """Admin password reset for a user"""
    from django.contrib.auth.models import User
    from django.contrib.auth.forms import SetPasswordForm

    user = get_object_or_404(User, pk=pk)

    if request.method == 'POST':
        form = SetPasswordForm(user, request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, f'Password for {user.username} has been reset successfully.')
            return redirect('user_detail', pk=user.pk)
    else:
        form = SetPasswordForm(user)

    context = {
        'form': form,
        'user_detail': user,
    }
    return render(request, 'records/user_password_reset.html', context)


# ============= GRAVEYARD MANAGEMENT =============

@login_required
@permission_required('records.view_graveyard', raise_exception=True)
def graveyard_list(request):
    """List all graveyards with statistics"""
    graveyards = Graveyard.objects.all().prefetch_related('grave_stands')

    # Search
    search = request.GET.get('search', '')
    if search:
        graveyards = graveyards.filter(
            Q(name__icontains=search) | Q(number__icontains=search)
        )

    # Statistics
    total_graveyards = Graveyard.objects.count()
    total_stands = GraveStand.objects.count()
    available_stands = GraveStand.objects.filter(status='available').count()
    occupied_stands = GraveStand.objects.filter(status='occupied').count()

    # Pagination
    paginator = Paginator(graveyards, 12)  # 12 cards per page (4x3 grid)
    page = request.GET.get('page', 1)
    page_obj = paginator.get_page(page)

    context = {
        'page_obj': page_obj,
        'is_paginated': paginator.num_pages > 1,
        'total_graveyards': total_graveyards,
        'total_stands': total_stands,
        'available_stands': available_stands,
        'occupied_stands': occupied_stands,
    }
    return render(request, 'records/graveyard_list.html', context)


@login_required
@permission_required('records.view_graveyard', raise_exception=True)
def graveyard_detail(request, pk):
    """View graveyard details with grave stands"""
    graveyard = get_object_or_404(Graveyard.objects.prefetch_related('grave_stands'), pk=pk)
    grave_stands = graveyard.grave_stands.all()[:10]  # Show first 10 stands

    context = {
        'graveyard': graveyard,
        'grave_stands': grave_stands,
    }
    return render(request, 'records/graveyard_detail.html', context)


@login_required
@permission_required('records.add_graveyard', raise_exception=True)
def graveyard_create(request):
    """Create new graveyard with optional auto-generation of grave stands"""
    from .forms import GraveyardForm

    if request.method == 'POST':
        form = GraveyardForm(request.POST)
        if form.is_valid():
            graveyard = form.save()

            # Auto-generate grave stands if requested
            number_of_stands = form.cleaned_data.get('number_of_stands')
            if number_of_stands and number_of_stands > 0:
                section_prefix = form.cleaned_data.get('section_prefix') or 'A'
                default_size = form.cleaned_data.get('default_size') or 'Single'
                default_price = form.cleaned_data.get('default_price') or 5000.00

                stands_created = 0
                for i in range(1, number_of_stands + 1):
                    stand_number = f"{section_prefix}-{i:03d}"  # e.g., A-001, A-002
                    try:
                        GraveStand.objects.create(
                            stand_number=stand_number,
                            section=f"Section {section_prefix}",
                            size=default_size,
                            status='available',
                            price=default_price,
                            graveyard=graveyard
                        )
                        stands_created += 1
                    except Exception as e:
                        # Skip if stand number already exists
                        continue

                # Update total capacity
                graveyard.total_capacity = stands_created
                graveyard.save()

                messages.success(
                    request,
                    f'Graveyard "{graveyard.name}" created successfully with {stands_created} grave stands generated.'
                )
            else:
                messages.success(request, f'Graveyard "{graveyard.name}" created successfully.')

            return redirect('graveyard_detail', pk=graveyard.pk)
    else:
        form = GraveyardForm()

    context = {
        'form': form,
        'object': None,
    }
    return render(request, 'records/graveyard_form.html', context)


@login_required
@permission_required('records.change_graveyard', raise_exception=True)
def graveyard_update(request, pk):
    """Edit existing graveyard"""
    from .forms import GraveyardForm

    graveyard = get_object_or_404(Graveyard, pk=pk)

    if request.method == 'POST':
        form = GraveyardForm(request.POST, instance=graveyard)
        if form.is_valid():
            graveyard = form.save()
            # Update total capacity to reflect current count
            graveyard.total_capacity = graveyard.grave_stands.count()
            graveyard.save()

            messages.success(request, f'Graveyard "{graveyard.name}" updated successfully.')
            return redirect('graveyard_detail', pk=graveyard.pk)
    else:
        form = GraveyardForm(instance=graveyard)

    context = {
        'form': form,
        'object': graveyard,
    }
    return render(request, 'records/graveyard_form.html', context)
