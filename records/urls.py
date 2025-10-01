# records/urls.py

from django.urls import path
from . import views

urlpatterns = [
    # ========== HOME & DASHBOARD ==========
    path('', views.landing_page, name='home'),
    path('dashboard/', views.enhanced_dashboard, name='dashboard'),
    path('enhanced-dashboard/', views.enhanced_dashboard, name='enhanced_dashboard'),

    # ========== GRAVEYARD MANAGEMENT ==========
    path('graveyards/', views.graveyard_list, name='graveyard_list'),
    path('graveyards/<int:pk>/', views.graveyard_detail, name='graveyard_detail'),
    path('graveyards/create/', views.graveyard_create, name='graveyard_create'),
    path('graveyards/<int:pk>/update/', views.graveyard_update, name='graveyard_update'),

    # ========== GRAVE STAND MANAGEMENT ==========
    path('gravestands/', views.GraveStandListView.as_view(), name='gravestand_list'),
    path('gravestands/<int:pk>/', views.GraveStandDetailView.as_view(), name='gravestand_detail'),
    path('gravestands/create/', views.GraveStandCreateView.as_view(), name='gravestand_create'),
    path('gravestands/<int:pk>/update/', views.GraveStandUpdateView.as_view(), name='gravestand_update'),
    path('gravestands/<int:pk>/delete/', views.GraveStandDeleteView.as_view(), name='gravestand_delete'),

    # ========== INFORMANT MANAGEMENT ==========
    path('informants/', views.InformantListView.as_view(), name='informant_list'),
    path('informants/<int:pk>/', views.InformantDetailView.as_view(), name='informant_detail'),
    path('informants/create/', views.InformantCreateView.as_view(), name='informant_create'),
    path('informants/<int:pk>/update/', views.InformantUpdateView.as_view(), name='informant_update'),

    # ========== DECEASED MANAGEMENT ==========
    path('deceased/', views.DeceasedListView.as_view(), name='deceased_list'),
    path('deceased/<int:pk>/', views.DeceasedDetailView.as_view(), name='deceased_detail'),
    path('deceased/create/', views.DeceasedCreateView.as_view(), name='deceased_create'),
    path('deceased/<int:pk>/update/', views.DeceasedUpdateView.as_view(), name='deceased_update'),

    # ========== GRAVE ASSIGNMENT ==========
    path('assign-grave/', views.assign_grave, name='assign_grave'),

    # ========== BULK UPLOAD ==========
    path('bulk-upload/', views.bulk_upload, name='bulk_upload'),
    path('upload/', views.upload_csv, name='upload_csv'),  # Legacy

    # ========== QUOTE MANAGEMENT ==========
    path('quotes/', views.QuoteListView.as_view(), name='quote_list'),
    path('quotes/<int:pk>/', views.QuoteDetailView.as_view(), name='quote_detail'),
    path('quotes/create/', views.QuoteCreateView.as_view(), name='quote_create'),
    path('quotes/<int:pk>/update/', views.QuoteUpdateView.as_view(), name='quote_update'),
    path('quotes/<int:pk>/convert-to-invoice/', views.convert_quote_to_invoice, name='convert_quote_to_invoice'),

    # ========== INVOICE MANAGEMENT ==========
    path('invoices/', views.InvoiceListView.as_view(), name='invoice_list'),
    path('invoices/<int:pk>/', views.InvoiceDetailView.as_view(), name='invoice_detail'),
    path('invoices/create/', views.InvoiceCreateView.as_view(), name='invoice_create'),
    path('invoices/<int:pk>/update/', views.InvoiceUpdateView.as_view(), name='invoice_update'),
    path('invoices/<int:pk>/print/', views.invoice_print, name='invoice_print'),

    # ========== TRANSACTION MANAGEMENT ==========
    path('transactions/', views.TransactionListView.as_view(), name='transaction_list'),
    path('transactions/<int:pk>/', views.TransactionDetailView.as_view(), name='transaction_detail'),
    path('transactions/create/', views.TransactionCreateView.as_view(), name='transaction_create'),
    path('transactions/<int:pk>/receipt/', views.transaction_receipt, name='transaction_receipt'),

    # ========== REPORTS & ANALYTICS ==========
    path('financial-report/', views.financial_report, name='financial_report'),
    path('analytics/', views.analytics_view, name='analytics'),  # Legacy
    path('export-logs/', views.export_search_logs, name='export_search_logs'),

    # ========== USER MANAGEMENT ==========
    path('register/', views.user_register, name='register'),
    path('users/', views.user_list, name='user_list'),
    path('users/<int:pk>/', views.user_detail, name='user_detail'),
    path('users/create/', views.user_create, name='user_create'),
    path('users/<int:pk>/edit/', views.user_edit, name='user_edit'),
    path('users/<int:pk>/activate/', views.user_activate, name='user_activate'),
    path('users/<int:pk>/deactivate/', views.user_deactivate, name='user_deactivate'),
    path('users/<int:pk>/password-reset/', views.user_password_reset, name='user_password_reset'),

    # ========== LEGACY VIEWS ==========
    path('search/', views.search_deceased, name='search_deceased'),
    path('activity/', views.log_activity, name='log_activity'),
]