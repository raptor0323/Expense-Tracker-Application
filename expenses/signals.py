from django.db.models.signals import post_save, pre_save, post_delete
from django.dispatch import receiver
from .models import Payment, TotalPayments, Expense, AccountTransfer
from django.db.models.signals import post_save, post_delete
from django.db import transaction
from .models import Expense, TotalPayments, Account, PettyCash
from .utils import sync_petty_cash_pool_spent

@receiver(pre_save, sender=Payment)
def _store_old_payment_amount(sender, instance, **kwargs):
    """Store old amount on the instance before save for delta calculation in post_save."""
    if not instance.pk:
        # new instance, nothing to store
        instance._old_amount = None
        return
    try:
        old = sender.objects.get(pk=instance.pk)
        instance._old_amount = old.amount
    except sender.DoesNotExist:
        instance._old_amount = None


@receiver(post_save, sender=Payment)
def add_or_update_payment_totalpayments(sender, instance, created, **kwargs):
	"""Handle Payment creates and updates by fully syncing TotalPayments."""
	if kwargs.get('raw'):
		return
	tp, _ = TotalPayments.objects.get_or_create(pk=1)
	tp.sync()


@receiver(post_delete, sender=Payment)
def remove_payment_from_totalpayments(sender, instance, **kwargs):
	"""Recalculate pool after payment deletion."""
	if kwargs.get('raw'):
		return
	tp, _ = TotalPayments.objects.get_or_create(pk=1)
	tp.sync()


# ============================================================================
# ACCOUNT TRANSFER SIGNALS: transfer money from payment total to account
# ============================================================================

@receiver(post_save, sender=AccountTransfer)
def transfer_to_account(sender, instance, created, **kwargs):
	"""
	When an AccountTransfer is created:
	- Deduct amount from TotalPayments.total_amount
	- Add amount to Account.balance
	"""
	if kwargs.get('raw'):
		return
	if not created:
		# Only handle creation, not updates
		return
	
	try:
		tp, _ = TotalPayments.objects.get_or_create(pk=1)
		tp.sync()
		
		# Add to account
		account = instance.account
		account.balance = (account.balance or 0) + instance.amount
		account.save()
	except Exception:
		pass


@receiver(post_delete, sender=AccountTransfer)
def refund_account_transfer(sender, instance, **kwargs):
	"""
	When an AccountTransfer is deleted:
	- Recalculate TotalPayments pool
	- Deduct amount from Account.balance
	"""
	if kwargs.get('raw'):
		return
	try:
		# Sync pool
		tp, _ = TotalPayments.objects.get_or_create(pk=1)
		tp.sync()
		
		# Deduct from account (allow negative if overdrawn)
		account = instance.account
		account.balance = (account.balance or 0) - instance.amount
		account.save()
	except Exception:
		pass

# ============================================================================
# EXPENSE SIGNALS: keep TotalPayments pool and Account balances consistent
# ============================================================================
@receiver(pre_save, sender=Expense)
def store_old_expense_state(sender, instance, **kwargs):
    """Capture old amount/account/petty_cash before update."""
    if kwargs.get('raw'):
        return
    if not instance.pk:
        return
    
    try:
        old = sender.objects.get(pk=instance.pk)
        instance._old_amount = old.amount if old.amount is not None else old.total()
        instance._old_account = old.account
        instance._old_petty_cash = old.petty_cash
    except sender.DoesNotExist:
        pass


@receiver(post_save, sender=Expense)
def expense_saved(sender, instance, created, **kwargs):
    """
    Handle Expense Create AND Update.
    - If Created: Deduct from Account/PettyCash
    - If Updated: Revert old deduction, Apply new deduction
    """
    if kwargs.get('raw'):
        return
    try:
        current_amount = instance.amount if instance.amount is not None else instance.total()
    except:
        current_amount = 0

    with transaction.atomic():
        if created:
            # ORIGINAL LOGIC for new records
            if not current_amount:
                return

            if instance.account:
                acc = instance.account
                acc.balance = (acc.balance or 0) - current_amount
                acc.save()
            elif instance.petty_cash_id:
                sync_petty_cash_pool_spent()
            return
        
        # UPDATE LOGIC
        # 1. Revert Old (Refund)
        old_amt = getattr(instance, '_old_amount', 0) or 0
        old_acc = getattr(instance, '_old_account', None)
        old_pc = getattr(instance, '_old_petty_cash', None)

        if old_acc:
            old_acc.balance = (old_acc.balance or 0) + old_amt
            old_acc.save()
        elif old_pc:
            sync_petty_cash_pool_spent()
        
        # 2. Apply New (Deduct)
        if not current_amount:
            return

        if instance.account:
            # Reload account to get fresh balance after potential refund above (if same account)
            if old_acc and old_acc.pk == instance.account.pk:
                 instance.account.refresh_from_db()
            
            acc = instance.account
            acc.balance = (acc.balance or 0) - current_amount
            acc.save()
        elif instance.petty_cash_id:
            sync_petty_cash_pool_spent()


# ===============================================================
# EXPENSE DELETED — REVERSE THE ABOVE LOGIC SAFELY
# ===============================================================
@receiver(post_delete, sender=Expense)
def expense_deleted(sender, instance, **kwargs):
    """
    When Expense is deleted:
    - ❌ Do NOT refund to TotalPayment pool
    - ✔ Refund amount to account if originally deducted
    - ✔ Refund petty cash spent if used
    """
    if kwargs.get('raw'):
        return
    try:
        amt = instance.amount if getattr(instance, "amount", None) else instance.total()
    except:
        amt = 0

    if not amt:
        return

    with transaction.atomic():

        # CASE 1 — Originally deducted from ACCOUNT
        if instance.account:
            acc = instance.account
            acc.balance = (acc.balance or 0) + amt
            acc.save()
            return

        # CASE 2 — Originally paid from petty cash (global pool)
        if instance.petty_cash_id:
            sync_petty_cash_pool_spent()
            return

        # CASE 3 — No account/petty cash → Nothing to undo
        return
    
@receiver(pre_save, sender=PettyCash)
def store_old_pettycash_state(sender, instance, **kwargs):
    """Capture old amount_given, account, and notes before update."""
    if kwargs.get('raw'):
        return
    if not instance.pk:
        return
    try:
        old = sender.objects.get(pk=instance.pk)
        instance._old_amount_given = old.amount_given
        instance._old_account = old.account
        instance._old_notes = old.notes
    except sender.DoesNotExist:
        pass

@receiver(post_save, sender=PettyCash)
def pettycash_saved(sender, instance, created, **kwargs):
    """
    When petty cash is created/updated:
    - Handle account deduction correctly for both new and updated records.
    - Skip account deduction for [REIMBURSEMENT] since it's internal to petty cash.
    """
    if kwargs.get('raw'):
        return

    current_amount = instance.amount_given or 0
    is_reimbursement = instance.notes and "[REIMBURSEMENT]" in instance.notes

    with transaction.atomic():
        if created:
            if current_amount <= 0 or is_reimbursement:
                return
            if instance.account:   # petty cash came from an account
                acc = instance.account
                acc.balance = (acc.balance or 0) - current_amount
                acc.save()
            return
        
        # UPDATE LOGIC
        old_amt = getattr(instance, '_old_amount_given', 0) or 0
        old_acc = getattr(instance, '_old_account', None)
        old_notes = getattr(instance, '_old_notes', '')
        was_reimbursement = old_notes and "[REIMBURSEMENT]" in old_notes

        # 1. Revert Old (Refund) if it wasn't a reimbursement
        if old_acc and not was_reimbursement:
            old_acc.balance = (old_acc.balance or 0) + old_amt
            old_acc.save()
        
        # 2. Apply New (Deduct) if it isn't a reimbursement
        if current_amount <= 0 or is_reimbursement:
            return
        
        if instance.account:
            # Reload account to get fresh balance after potential refund above (if same account)
            if old_acc and old_acc.pk == instance.account.pk and not was_reimbursement:
                 instance.account.refresh_from_db()
            
            acc = instance.account
            acc.balance = (acc.balance or 0) - current_amount
            acc.save()

@receiver(post_delete, sender=PettyCash)
def pettycash_deleted(sender, instance, **kwargs):
    """
    When petty cash is deleted:
    - Refund only amount_given to the account
    - Skip refund if it was a reimbursement
    """
    if kwargs.get('raw'):
        return
    amt = instance.amount_given or 0
    is_reimbursement = instance.notes and "[REIMBURSEMENT]" in instance.notes
    
    if amt <= 0 or is_reimbursement:
        return

    if instance.account:
        acc = instance.account
        acc.balance = (acc.balance or 0) + amt
        acc.save()

