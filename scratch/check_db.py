
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'expence_manage_system.settings')
django.setup()

from expenses.models import Payment, AccountTransfer, TotalPayments, Account, Expense

def check_pool():
    payments_sum = Payment.objects.aggregate(total=django.db.models.Sum("amount"))["total"] or 0
    transfers_out = AccountTransfer.objects.aggregate(total=django.db.models.Sum("amount"))["total"] or 0
    expenses_sum = Expense.objects.aggregate(total=django.db.models.Sum("amount"))["total"] or 0
    
    tp = TotalPayments.objects.get_or_create(pk=1)[0]
    
    print(f"--- DB Summary ---")
    print(f"Payments Sum: {payments_sum}")
    print(f"Transfers Out: {transfers_out}")
    print(f"Expenses Sum: {expenses_sum}")
    print(f"TotalPayments.total_amount: {tp.total_amount}")
    print(f"TotalPayments.revenue: {tp.revenue}")
    print(f"------------------")
    print(f"Calculated Pool (Payments - Transfers): {payments_sum - transfers_out}")

if __name__ == '__main__':
    check_pool()
