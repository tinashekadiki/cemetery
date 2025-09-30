from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User, Group
from django.core.exceptions import ValidationError
from django.db import models
from .models import (
    GraveStand, Deceased, Informant, Activity,
    Quote, Invoice, Transaction, Graveyard
)


class GraveStandForm(forms.ModelForm):
    class Meta:
        model = GraveStand
        fields = ['stand_number', 'section', 'size', 'status', 'price', 'graveyard']
        widgets = {
            'stand_number': forms.TextInput(attrs={'class': 'form-control'}),
            'section': forms.TextInput(attrs={'class': 'form-control'}),
            'size': forms.TextInput(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'graveyard': forms.Select(attrs={'class': 'form-select'}),
        }


class GraveyardForm(forms.ModelForm):
    class Meta:
        model = Graveyard
        fields = ['name', 'number']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'number': forms.TextInput(attrs={'class': 'form-control'}),
        }


class InformantForm(forms.ModelForm):
    class Meta:
        model = Informant
        fields = ['name', 'contact', 'relation', 'id_number', 'address']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'contact': forms.TextInput(attrs={'class': 'form-control'}),
            'relation': forms.TextInput(attrs={'class': 'form-control'}),
            'id_number': forms.TextInput(attrs={'class': 'form-control'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class DeceasedForm(forms.ModelForm):
    class Meta:
        model = Deceased
        fields = [
            'name', 'date_of_birth', 'date_of_death', 'id_number',
            'cause_of_death', 'graveyard', 'grave_stand', 'informant', 'burial_date'
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'date_of_birth': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'date_of_death': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'id_number': forms.TextInput(attrs={'class': 'form-control'}),
            'cause_of_death': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'graveyard': forms.Select(attrs={'class': 'form-select'}),
            'grave_stand': forms.Select(attrs={'class': 'form-select'}),
            'informant': forms.Select(attrs={'class': 'form-select'}),
            'burial_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Filter grave stands to show only available ones (unless editing)
        if not self.instance.pk:
            self.fields['grave_stand'].queryset = GraveStand.objects.filter(status='available')
        else:
            # When editing, include current grave stand even if occupied
            self.fields['grave_stand'].queryset = GraveStand.objects.filter(
                models.Q(status='available') | models.Q(pk=self.instance.grave_stand_id)
            )

    def clean_grave_stand(self):
        grave_stand = self.cleaned_data.get('grave_stand')
        if grave_stand:
            # Check if grave stand is already occupied by another deceased
            if grave_stand.status == 'occupied' and grave_stand.deceased_person != self.instance:
                raise ValidationError(
                    f'This grave stand is already occupied by {grave_stand.deceased_person.name}'
                )
        return grave_stand


class GraveAssignmentForm(forms.Form):
    """Form for assigning a deceased person to a grave stand"""
    deceased = forms.ModelChoiceField(
        queryset=Deceased.objects.filter(grave_stand__isnull=True).select_related('graveyard').order_by('name'),
        widget=forms.Select(attrs={
            'class': 'form-select',
            'required': True
        }),
        label="Select Deceased Person",
        empty_label="-- Select Deceased Person --"
    )
    grave_stand = forms.ModelChoiceField(
        queryset=GraveStand.objects.filter(status='available').select_related('graveyard').order_by('graveyard__name', 'section', 'stand_number'),
        widget=forms.Select(attrs={
            'class': 'form-select',
            'required': True
        }),
        label="Select Available Grave Stand",
        empty_label="-- Select Grave Stand --"
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Customize the display of grave stands to include graveyard and price
        self.fields['grave_stand'].label_from_instance = self.grave_stand_label
        self.fields['deceased'].label_from_instance = self.deceased_label

    def grave_stand_label(self, obj):
        """Custom label for grave stand dropdown"""
        return f"{obj.stand_number} - {obj.section} | {obj.graveyard.name} | ${obj.price}"

    def deceased_label(self, obj):
        """Custom label for deceased dropdown"""
        return f"{obj.name} (ID: {obj.id_number}) | {obj.graveyard.name} | Died: {obj.date_of_death.strftime('%Y-%m-%d')}"

    def save(self):
        deceased = self.cleaned_data['deceased']
        grave_stand = self.cleaned_data['grave_stand']

        deceased.grave_stand = grave_stand
        deceased.save()  # This will auto-update grave_stand status to 'occupied'

        return deceased


class ActivityForm(forms.ModelForm):
    class Meta:
        model = Activity
        fields = ['deceased', 'activity_type', 'activity_date']
        widgets = {
            'deceased': forms.Select(attrs={'class': 'form-select'}),
            'activity_type': forms.Select(attrs={'class': 'form-select'}),
            'activity_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }


class QuoteForm(forms.ModelForm):
    class Meta:
        model = Quote
        fields = ['informant', 'grave_stand', 'amount', 'additional_fees', 'notes', 'status', 'valid_until']
        widgets = {
            'informant': forms.Select(attrs={'class': 'form-select'}),
            'grave_stand': forms.Select(attrs={'class': 'form-select'}),
            'amount': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'additional_fees': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'valid_until': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Pre-fill amount from grave stand price
        if 'grave_stand' in self.data:
            try:
                grave_stand_id = int(self.data.get('grave_stand'))
                grave_stand = GraveStand.objects.get(id=grave_stand_id)
                self.fields['amount'].initial = grave_stand.price
            except (ValueError, GraveStand.DoesNotExist):
                pass


class InvoiceForm(forms.ModelForm):
    class Meta:
        model = Invoice
        fields = ['quote', 'informant', 'deceased', 'amount', 'additional_fees', 'tax', 'status', 'due_date', 'notes']
        widgets = {
            'quote': forms.Select(attrs={'class': 'form-select'}),
            'informant': forms.Select(attrs={'class': 'form-select'}),
            'deceased': forms.Select(attrs={'class': 'form-select'}),
            'amount': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'additional_fees': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'tax': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'due_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # If quote is selected, pre-fill related fields
        if 'quote' in self.data:
            try:
                quote_id = int(self.data.get('quote'))
                quote = Quote.objects.get(id=quote_id)
                self.fields['informant'].initial = quote.informant
                self.fields['amount'].initial = quote.amount
                self.fields['additional_fees'].initial = quote.additional_fees
            except (ValueError, Quote.DoesNotExist):
                pass


class TransactionForm(forms.ModelForm):
    class Meta:
        model = Transaction
        fields = ['invoice', 'amount', 'payment_method', 'reference_number', 'status', 'notes']
        widgets = {
            'invoice': forms.Select(attrs={'class': 'form-select'}),
            'amount': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'payment_method': forms.Select(attrs={'class': 'form-select'}),
            'reference_number': forms.TextInput(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Filter invoices to show only those with outstanding balance
        self.fields['invoice'].queryset = Invoice.objects.exclude(status='paid')


class BulkUploadForm(forms.Form):
    file = forms.FileField(
        label="Upload CSV/Excel File",
        widget=forms.FileInput(attrs={'class': 'form-control', 'accept': '.csv,.xlsx,.xls'}),
        help_text="Supported formats: CSV, Excel (.xlsx, .xls)"
    )


# ============= USER MANAGEMENT FORMS =============

class UserRegistrationForm(UserCreationForm):
    """Form for user self-registration"""
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={'class': 'form-control'})
    )
    first_name = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    last_name = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )

    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'password1', 'password2']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update({'class': 'form-control'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control'})

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        user.is_active = False  # Require admin activation
        if commit:
            user.save()
        return user


class UserCreateForm(UserCreationForm):
    """Form for admin to create users"""
    email = forms.EmailField(
        required=False,
        widget=forms.EmailInput(attrs={'class': 'form-control'})
    )
    first_name = forms.CharField(
        max_length=150,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    last_name = forms.CharField(
        max_length=150,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    is_active = forms.BooleanField(
        initial=True,
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
    is_staff = forms.BooleanField(
        initial=False,
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
    is_superuser = forms.BooleanField(
        initial=False,
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
    groups = forms.ModelMultipleChoiceField(
        queryset=Group.objects.all(),
        required=False,
        widget=forms.SelectMultiple(attrs={'class': 'form-select', 'size': '8'})
    )

    class Meta:
        model = User
        fields = [
            'username', 'email', 'first_name', 'last_name',
            'password1', 'password2', 'is_active', 'is_staff',
            'is_superuser', 'groups'
        ]
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update({'class': 'form-control'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control'})


class UserEditForm(forms.ModelForm):
    """Form for admin to edit existing users"""
    groups = forms.ModelMultipleChoiceField(
        queryset=Group.objects.all(),
        required=False,
        widget=forms.SelectMultiple(attrs={'class': 'form-select', 'size': '8'})
    )

    class Meta:
        model = User
        fields = [
            'username', 'email', 'first_name', 'last_name',
            'is_active', 'is_staff', 'is_superuser', 'groups'
        ]
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'is_staff': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'is_superuser': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
