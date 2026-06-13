"""
Test script to verify that Expense creation deducts from TotalPayments.available_amount
"""
from expenses.models import Expense, TotalPayments

# Get or create TotalPayments singleton
tp, _ = TotalPayments.objects.get_or_create(pk=1)

print("=" * 60)
print("TESTING EXPENSE SIGNALS")
print("=" * 60)

# Show initial state
print(f"\n1. Initial TotalPayments state:")
print(f"   total_amount: {tp.total_amount}")
print(f"   available_amount: {tp.available_amount}")
print(f"   revenue: {tp.revenue}")

# Create an expense with total 5000 (e.g., 2000 rent + 3000 salary)
print(f"\n2. Creating Expense with rent=2000, salary=3000 (total=5000)...")
expense1 = Expense.objects.create(
    rent=2000,
    salary=3000,
    utilities=0,
    tea=0,
    light_bill=0,
    travel=0,
    other=0,
    sponsorship=0
)
print(f"   Expense created: id={expense1.id}, total={expense1.total()}")

# Refresh TotalPayments from DB
tp.refresh_from_db()
print(f"\n3. After creating expense:")
print(f"   total_amount: {tp.total_amount}")
print(f"   available_amount: {tp.available_amount} (should be -5000)")
print(f"   revenue: {tp.revenue}")

# Update the expense to increase it (from 5000 to 6000)
print(f"\n4. Updating expense: increasing rent from 2000 to 3000 (total becomes 6000)...")
expense1.rent = 3000
expense1.save()

# Refresh TotalPayments from DB
tp.refresh_from_db()
print(f"\n5. After updating expense (total increased by 1000):")
print(f"   total_amount: {tp.total_amount}")
print(f"   available_amount: {tp.available_amount} (should be -6000)")
print(f"   revenue: {tp.revenue}")

# Create another expense with total 1500
print(f"\n6. Creating another Expense with utilities=1500 (total=1500)...")
expense2 = Expense.objects.create(
    rent=0,
    salary=0,
    utilities=1500,
    tea=0,
    light_bill=0,
    travel=0,
    other=0,
    sponsorship=0
)
print(f"   Expense created: id={expense2.id}, total={expense2.total()}")

# Refresh TotalPayments from DB
tp.refresh_from_db()
print(f"\n7. After creating second expense:")
print(f"   total_amount: {tp.total_amount}")
print(f"   available_amount: {tp.available_amount} (should be -7500)")
print(f"   revenue: {tp.revenue}")

# Delete the first expense
print(f"\n8. Deleting first expense (refunds 6000)...")
expense1.delete()

# Refresh TotalPayments from DB
tp.refresh_from_db()
print(f"\n9. After deleting first expense:")
print(f"   total_amount: {tp.total_amount}")
print(f"   available_amount: {tp.available_amount} (should be -1500)")
print(f"   revenue: {tp.revenue}")

# Cleanup
print(f"\n10. Cleaning up test data...")
Expense.objects.filter(id=expense2.id).delete()
tp.refresh_from_db()
print(f"    After cleanup:")
print(f"    total_amount: {tp.total_amount}")
print(f"    available_amount: {tp.available_amount} (should be 0)")
print(f"    revenue: {tp.revenue}")

print("\n" + "=" * 60)
print("TEST COMPLETE")
print("=" * 60)
