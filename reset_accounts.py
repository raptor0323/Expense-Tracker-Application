
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'expence_manage_system.settings')
django.setup()

from expenses.models import Account, AccountTransfer

def reset_accounts():
    print("Resetting Account Balances...")
    
    # 1. Zero out all Account balances
    updated_count = Account.objects.update(balance=0)
    print(f"Set balance to 0 for {updated_count} accounts.")

    # 2. Delete all Account Transfers (to clean history)
    deleted_count, _ = AccountTransfer.objects.all().delete()
    print(f"Deleted {deleted_count} account transfer records.")
    
    # Verify
    for acc in Account.objects.all():
        print(f"Account: {acc.name}, Balance: {acc.balance}")

if __name__ == '__main__':
    reset_accounts()
