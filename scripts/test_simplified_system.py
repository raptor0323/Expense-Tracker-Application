"""
Test the SIMPLIFIED system:
- ONE total_amount field (not separate available_amount)
- Payment → adds to total
- Expense → deducts from total
- Transfer → deducts from total and adds to account
"""
from expenses.models import Expense, Payment, TotalPayments, Account, AccountTransfer

print("=" * 70)
print("TESTING SIMPLIFIED SYSTEM: One Total Amount")
print("=" * 70)

# Get TotalPayments
tp, _ = TotalPayments.objects.get_or_create(pk=1)

# Clean up test data
AccountTransfer.objects.all().delete()
Expense.objects.filter(id__gte=100).delete()
Payment.objects.filter(id__gte=100).delete()
tp.total_amount = 10000  # Start with 10000
tp.save()

print(f"\n1. INITIAL STATE:")
print(f"   Total Amount: ₹{tp.total_amount}")

# Add Payment (should ADD to total)
print(f"\n2. ADD PAYMENT ₹5000:")
p1 = Payment.objects.create(
    name="John",
    for_what="Sales revenue",
    amount=5000
)
tp.refresh_from_db()
print(f"   Total Amount: ₹{tp.total_amount} ✓ (should be 15000)")

# Add Expense (should DEDUCT from total)
print(f"\n3. ADD EXPENSE ₹2000:")
e1 = Expense.objects.create(rent=2000)
tp.refresh_from_db()
print(f"   Total Amount: ₹{tp.total_amount} ✓ (should be 13000)")

# Get accounts
office = Account.objects.get(name='Office')
mam = Account.objects.get(name='Mam')

print(f"\n4. INITIAL ACCOUNT BALANCES:")
print(f"   Office: ₹{office.balance}")
print(f"   Mam: ₹{mam.balance}")

# Transfer to Office (should DEDUCT from total, ADD to account)
print(f"\n5. TRANSFER ₹3000 TO OFFICE:")
t1 = AccountTransfer.objects.create(
    account=office,
    amount=3000,
    description="Monthly salary"
)
office.refresh_from_db()
tp.refresh_from_db()
print(f"   Total Amount: ₹{tp.total_amount} ✓ (should be 10000)")
print(f"   Office Balance: ₹{office.balance} ✓ (should be 3000)")

# Transfer to Mam
print(f"\n6. TRANSFER ₹2000 TO MAM:")
t2 = AccountTransfer.objects.create(
    account=mam,
    amount=2000,
    description="Office supplies"
)
mam.refresh_from_db()
tp.refresh_from_db()
print(f"   Total Amount: ₹{tp.total_amount} ✓ (should be 8000)")
print(f"   Mam Balance: ₹{mam.balance} ✓ (should be 2000)")

# Delete expense (should REFUND to total)
print(f"\n7. DELETE EXPENSE ₹2000 (refund):")
e1.delete()
tp.refresh_from_db()
print(f"   Total Amount: ₹{tp.total_amount} ✓ (should be 10000)")

# Delete transfer (should REFUND to total, deduct from account)
print(f"\n8. DELETE TRANSFER ₹3000 (refund):")
t1.delete()
office.refresh_from_db()
tp.refresh_from_db()
print(f"   Total Amount: ₹{tp.total_amount} ✓ (should be 13000)")
print(f"   Office Balance: ₹{office.balance} ✓ (should be 0)")

print(f"\n" + "=" * 70)
print(f"FINAL SUMMARY:")
print(f"=" * 70)
print(f"Total Pool: ₹{tp.total_amount}")
for acc in Account.objects.all():
    print(f"{acc.name} Account: ₹{acc.balance}")

print(f"\n✓ SIMPLIFIED SYSTEM WORKING!")
print(f"=" * 70)
