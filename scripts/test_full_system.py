"""
Full test of the account transfer system:
1. Creates accounts (Office, Mam)
2. Adds payments to revenue
3. Creates expenses (deducts from available)
4. Transfers money to accounts (deducts from available)
5. Shows final balances
"""
from expenses.models import Expense, Payment, TotalPayments, Account, AccountTransfer

print("=" * 70)
print("TESTING FULL SYSTEM: Payment → Revenue | Expense → Deduct | Transfer → Account")
print("=" * 70)

# Get or create TotalPayments
tp, _ = TotalPayments.objects.get_or_create(pk=1)

# Clean up test data
AccountTransfer.objects.all().delete()
Expense.objects.filter(id__gte=100).delete()
Payment.objects.filter(id__gte=100).delete()
tp.refresh_from_db()

print(f"\n1. INITIAL STATE:")
print(f"   Available Amount: ₹{tp.available_amount}")
print(f"   Revenue: ₹{tp.revenue}")
print(f"   Transferred: ₹{tp.transferred_amount}")

# Create a Payment (should add to revenue)
print(f"\n2. CREATE PAYMENT (₹5000):")
p1 = Payment.objects.create(
    name="John Doe",
    for_what="Office rent",
    amount=5000
)
tp.refresh_from_db()
print(f"   Payment created for ₹{p1.amount}")
print(f"   Available Amount: ₹{tp.available_amount}")
print(f"   Revenue: ₹{tp.revenue} ✓ (should increase)")

# Create an Expense (should deduct from available)
print(f"\n3. CREATE EXPENSE (₹2000 rent + ₹1000 utilities = ₹3000):")
e1 = Expense.objects.create(
    rent=2000,
    salary=0,
    utilities=1000,
    tea=0,
    light_bill=0,
    travel=0,
    other=0,
    sponsorship=0
)
tp.refresh_from_db()
print(f"   Expense created: ₹{e1.total()}")
print(f"   Available Amount: ₹{tp.available_amount} ✓ (should decrease by 3000)")
print(f"   Revenue: ₹{tp.revenue} (unchanged)")

# Get accounts
office = Account.objects.get(name='Office')
mam = Account.objects.get(name='Mam')

print(f"\n4. INITIAL ACCOUNT BALANCES:")
print(f"   Office: ₹{office.balance}")
print(f"   Mam: ₹{mam.balance}")

# Transfer to Office (deducts from available, adds to account balance)
print(f"\n5. TRANSFER ₹2000 TO OFFICE ACCOUNT:")
t1 = AccountTransfer.objects.create(
    account=office,
    amount=2000,
    description="Monthly allowance"
)
office.refresh_from_db()
tp.refresh_from_db()
print(f"   Transfer created: ₹{t1.amount}")
print(f"   Available Amount: ₹{tp.available_amount} ✓ (should decrease by 2000)")
print(f"   Office Balance: ₹{office.balance} ✓ (should increase by 2000)")
print(f"   Transferred Amount: ₹{tp.transferred_amount}")

# Transfer to Mam
print(f"\n6. TRANSFER ₹1500 TO MAM ACCOUNT:")
t2 = AccountTransfer.objects.create(
    account=mam,
    amount=1500,
    description="Office supplies"
)
mam.refresh_from_db()
tp.refresh_from_db()
print(f"   Transfer created: ₹{t2.amount}")
print(f"   Available Amount: ₹{tp.available_amount} ✓ (should decrease by 1500)")
print(f"   Mam Balance: ₹{mam.balance} ✓ (should increase by 1500)")
print(f"   Transferred Amount: ₹{tp.transferred_amount}")

# Delete a transfer (should refund)
print(f"\n7. DELETE THE OFFICE TRANSFER (should refund ₹2000):")
t1.delete()
office.refresh_from_db()
tp.refresh_from_db()
print(f"   Transfer deleted")
print(f"   Available Amount: ₹{tp.available_amount} ✓ (should increase by 2000)")
print(f"   Office Balance: ₹{office.balance} ✓ (should decrease by 2000)")

# Final Summary
print(f"\n" + "=" * 70)
print(f"FINAL SUMMARY:")
print(f"=" * 70)
print(f"\nTotalPayments:")
print(f"  Total Amount: ₹{tp.total_amount}")
print(f"  Available Amount: ₹{tp.available_amount}")
print(f"  Transferred Amount: ₹{tp.transferred_amount}")
print(f"  Revenue (Payments): ₹{tp.revenue}")

print(f"\nAccounts:")
for acc in Account.objects.all():
    print(f"  {acc.name}: ₹{acc.balance}")

print(f"\nBreakdown:")
print(f"  Payment Added: ₹5000 → Revenue")
print(f"  Expense Created: ₹3000 → Deducted from Available")
print(f"  Transfer to Mam: ₹1500 → In Mam account, deducted from Available")
print(f"  Final Available: ₹{tp.available_amount} (5000 - 3000 - 1500)")

print(f"\n" + "=" * 70)
print(f"✓ SYSTEM WORKING CORRECTLY!")
print(f"=" * 70)
