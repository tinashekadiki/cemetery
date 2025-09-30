from django.contrib import admin
from .models import (
    Graveyard, GraveStand, Informant, Deceased,
    Activity, Quote, Invoice, Transaction, SearchLog
)


@admin.register(Graveyard)
class GraveyardAdmin(admin.ModelAdmin):
    list_display = ['name', 'number']
    search_fields = ['name', 'number']


@admin.register(GraveStand)
class GraveStandAdmin(admin.ModelAdmin):
    list_display = ['stand_number', 'section', 'size', 'status', 'price', 'graveyard']
    list_filter = ['status', 'section', 'graveyard']
    search_fields = ['stand_number', 'section']


@admin.register(Informant)
class InformantAdmin(admin.ModelAdmin):
    list_display = ['name', 'contact', 'relation', 'id_number']
    search_fields = ['name', 'contact', 'id_number']


@admin.register(Deceased)
class DeceasedAdmin(admin.ModelAdmin):
    list_display = ['name', 'id_number', 'date_of_death', 'graveyard', 'grave_stand']
    list_filter = ['graveyard', 'date_of_death']
    search_fields = ['name', 'id_number']
    date_hierarchy = 'date_of_death'


@admin.register(Activity)
class ActivityAdmin(admin.ModelAdmin):
    list_display = ['deceased', 'activity_type', 'activity_date']
    list_filter = ['activity_type', 'activity_date']


@admin.register(Quote)
class QuoteAdmin(admin.ModelAdmin):
    list_display = ['quote_number', 'informant', 'amount', 'status', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['quote_number', 'informant__name']
    readonly_fields = ['quote_number']


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ['invoice_number', 'informant', 'total_amount', 'status', 'due_date']
    list_filter = ['status', 'created_at']
    search_fields = ['invoice_number', 'informant__name']
    readonly_fields = ['invoice_number']


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ['transaction_number', 'invoice', 'amount', 'payment_method', 'status', 'transaction_date']
    list_filter = ['status', 'payment_method', 'transaction_date']
    search_fields = ['transaction_number', 'reference_number']
    readonly_fields = ['transaction_number']


@admin.register(SearchLog)
class SearchLogAdmin(admin.ModelAdmin):
    list_display = ['query', 'result_count', 'timestamp']
    list_filter = ['timestamp']
    search_fields = ['query']
