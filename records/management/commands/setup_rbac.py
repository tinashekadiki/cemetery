from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from records.models import GraveStand, Deceased, Informant, Quote, Invoice, Transaction


class Command(BaseCommand):
    help = 'Set up Role-Based Access Control (RBAC) groups and permissions'

    def handle(self, *args, **kwargs):
        # Define roles and their permissions
        roles = {
            'ADMIN': {
                'description': 'Full system access',
                'permissions': 'all'
            },
            'MANAGER': {
                'description': 'View all records, manage quotes/invoices, view analytics',
                'models': [
                    ('gravestand', ['view', 'add', 'change']),
                    ('deceased', ['view', 'add', 'change']),
                    ('informant', ['view', 'add', 'change']),
                    ('quote', ['view', 'add', 'change', 'delete']),
                    ('invoice', ['view', 'add', 'change']),
                    ('transaction', ['view', 'add']),
                    ('activity', ['view', 'add']),
                    ('searchlog', ['view']),
                ]
            },
            'CASHIER': {
                'description': 'Process payments, view invoices',
                'models': [
                    ('deceased', ['view']),
                    ('informant', ['view']),
                    ('invoice', ['view']),
                    ('transaction', ['view', 'add', 'change']),
                    ('gravestand', ['view']),
                ]
            },
            'GRAVE_CREATOR': {
                'description': 'Manage grave stands only',
                'models': [
                    ('gravestand', ['view', 'add', 'change', 'delete']),
                    ('graveyard', ['view', 'add']),
                ]
            },
        }

        for role_name, role_data in roles.items():
            group, created = Group.objects.get_or_create(name=role_name)

            if created:
                self.stdout.write(self.style.SUCCESS(f'✓ Created group: {role_name}'))
            else:
                self.stdout.write(f'Group already exists: {role_name}')
                # Clear existing permissions
                group.permissions.clear()

            # Add permissions
            if role_data.get('permissions') == 'all':
                # ADMIN gets all permissions
                all_permissions = Permission.objects.all()
                group.permissions.set(all_permissions)
                self.stdout.write(f'  → Granted all permissions to {role_name}')
            else:
                # Add specific model permissions
                for model_name, actions in role_data.get('models', []):
                    for action in actions:
                        try:
                            permission = Permission.objects.get(
                                codename=f'{action}_{model_name}'
                            )
                            group.permissions.add(permission)
                            self.stdout.write(f'  → Added {action}_{model_name}')
                        except Permission.DoesNotExist:
                            self.stdout.write(
                                self.style.WARNING(f'  ⚠ Permission not found: {action}_{model_name}')
                            )

        self.stdout.write(self.style.SUCCESS('\n✓ RBAC setup completed!'))
        self.stdout.write('\nRole Descriptions:')
        for role_name, role_data in roles.items():
            self.stdout.write(f"  • {role_name}: {role_data['description']}")
