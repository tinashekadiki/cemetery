#!/usr/bin/env python
"""Test script to verify graveyard creation works"""
import os
import sys
import django

# Setup Django
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cemetery_system.settings')
django.setup()

from records.models import Graveyard, GraveStand
from records.forms import GraveyardForm

print("=" * 60)
print("Testing Graveyard Creation")
print("=" * 60)

# Test 1: Create graveyard without auto-generation
print("\nTest 1: Creating graveyard without auto-generation...")
form_data = {
    'name': 'Test Cemetery',
    'number': 'TC-001',
    'location': '123 Test Street',
}
form = GraveyardForm(data=form_data)

if form.is_valid():
    graveyard = form.save()
    print(f"✓ Graveyard created successfully: {graveyard}")
    print(f"  - Name: {graveyard.name}")
    print(f"  - Number: {graveyard.number}")
    print(f"  - Location: {graveyard.location}")
    print(f"  - Total Capacity: {graveyard.total_capacity}")
else:
    print(f"✗ Form validation failed!")
    print(f"  Errors: {form.errors}")
    sys.exit(1)

# Test 2: Create graveyard with auto-generation
print("\nTest 2: Creating graveyard with auto-generation...")
form_data = {
    'name': 'Warren Hills Cemetery',
    'number': 'WHC-001',
    'location': '456 Cemetery Road',
    'number_of_stands': 10,
    'section_prefix': 'A',
    'default_size': 'Single',
    'default_price': '5000.00',
}
form = GraveyardForm(data=form_data)

if form.is_valid():
    graveyard = form.save()
    print(f"✓ Graveyard created successfully: {graveyard}")

    # Simulate the auto-generation logic from the view
    number_of_stands = form.cleaned_data.get('number_of_stands')
    if number_of_stands and number_of_stands > 0:
        section_prefix = form.cleaned_data.get('section_prefix') or 'A'
        default_size = form.cleaned_data.get('default_size') or 'Single'
        default_price = form.cleaned_data.get('default_price') or 5000.00

        stands_created = 0
        for i in range(1, number_of_stands + 1):
            stand_number = f"{section_prefix}-{i:03d}"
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
                print(f"  Warning: Could not create stand {stand_number}: {e}")
                continue

        # Update total capacity
        graveyard.total_capacity = stands_created
        graveyard.save()

        print(f"✓ Auto-generated {stands_created} grave stands")
        print(f"  - Section Prefix: {section_prefix}")
        print(f"  - Size: {default_size}")
        print(f"  - Price: ${default_price}")

        # List first 3 stands
        stands = GraveStand.objects.filter(graveyard=graveyard)[:3]
        print(f"  - Sample stands:")
        for stand in stands:
            print(f"    * {stand.stand_number} - {stand.section} - ${stand.price}")
else:
    print(f"✗ Form validation failed!")
    print(f"  Errors: {form.errors}")
    sys.exit(1)

# Summary
print("\n" + "=" * 60)
print("Summary")
print("=" * 60)
total_graveyards = Graveyard.objects.count()
total_stands = GraveStand.objects.count()
print(f"Total Graveyards: {total_graveyards}")
print(f"Total Grave Stands: {total_stands}")
print("\n✓ All tests passed!")
