"""
Create initial Office and Mam accounts if they don't exist.
"""
from expenses.models import Account

office, created = Account.objects.get_or_create(
    name='Office',
    defaults={'balance': 0, 'notes': 'Office account for storing funds'}
)
if created:
    print("✓ Created Office account")
else:
    print("✓ Office account already exists")

mam, created = Account.objects.get_or_create(
    name='Mam',
    defaults={'balance': 0, 'notes': 'Mam account for storing funds'}
)
if created:
    print("✓ Created Mam account")
else:
    print("✓ Mam account already exists")

print("\nAccounts:")
for acc in Account.objects.all():
    print(f"  {acc.name}: ₹{acc.balance}")
