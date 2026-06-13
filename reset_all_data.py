import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'expence_manage_system.settings')
django.setup()

from expenses.models import Expense, Payment, PettyCash, AccountTransfer, TotalPayments, Account

def reset_db():
    print("Deleting all Expenses...")
    Expense.objects.all().delete()
    
    print("Deleting all Petty Cash...")
    PettyCash.objects.all().delete()
    
    print("Deleting all Account Transfers...")
    AccountTransfer.objects.all().delete()
    
    print("Deleting all Payments...")
    Payment.objects.all().delete()
    
    print("Resetting TotalPayments...")
    tp = TotalPayments.objects.first()
    if tp:
        tp.total_amount = 0
        tp.revenue = 0
        tp.save()
        
    print("Resetting Account balances...")
    Account.objects.update(balance=0)
    
    print("Database cleared. Ready for fresh data.")

if __name__ == '__main__':
    reset_db()
