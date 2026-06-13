from django.db.models import Sum, Q

from .models import PettyCash, Expense

# Internal row used only as an Expense FK anchor — not a real top-up / employee.
PETTY_CASH_POOL_NAME = '__PETTY_CASH_POOL__'


def is_petty_cash_pool_record(pc):
    return pc and pc.employee_name == PETTY_CASH_POOL_NAME


def is_reimbursement_record(pc):
    return bool(pc.notes and '[REIMBURSEMENT]' in pc.notes)


def get_petty_cash_pool_record():
    """Single system record linking all petty-cash expenses (employee names are not used)."""
    pool, _ = PettyCash.objects.get_or_create(
        employee_name=PETTY_CASH_POOL_NAME,
        defaults={
            'amount_given': 0,
            'amount_spent': 0,
            'purpose': 'System pool (expense tracking)',
        },
    )
    return pool


def get_total_expense_spent_from_petty_cash():
    """Sum of all expenses paid from petty cash (global, not per employee)."""
    total = 0.0
    for expense in Expense.objects.filter(petty_cash__isnull=False).iterator():
        total += float(expense.total() or 0)
    return total


def sync_petty_cash_pool_spent():
    """Keep the pool row's amount_spent aligned with expense totals (for list display)."""
    pool = get_petty_cash_pool_record()
    total_spent = get_total_expense_spent_from_petty_cash()
    if float(pool.amount_spent or 0) != total_spent:
        pool.amount_spent = total_spent
        pool.save(update_fields=['amount_spent'])


def get_petty_cash_totals():
    """
    Global petty cash ledger (employee names on top-up rows are nominal only).

    - Top-ups: sum of amount_given on non-reimbursement, non-pool rows
    - Spending: sum of all expenses paid from petty cash
    - Overspend: from_employee = spent - topups (when spent exceeds pool)
    - Reimbursements: reduce from_employee debt only (excess does not inflate balance)
    """
    topup_qs = PettyCash.objects.exclude(employee_name=PETTY_CASH_POOL_NAME).filter(
        Q(notes__isnull=True) | ~Q(notes__contains='[REIMBURSEMENT]')
    )
    total_amount_given = float(topup_qs.aggregate(t=Sum('amount_given'))['t'] or 0)

    total_amount_spent = get_total_expense_spent_from_petty_cash()

    reimb_qs = PettyCash.objects.filter(notes__contains='[REIMBURSEMENT]').exclude(
        employee_name=PETTY_CASH_POOL_NAME
    )
    reimbursement_payback = 0.0
    for pc in reimb_qs:
        reimbursement_payback += float(pc.amount_given or 0) - float(pc.amount_spent or 0)

    net = total_amount_given - total_amount_spent
    if net >= 0:
        live_balance = net
        from_employee = 0.0
    else:
        live_balance = 0.0
        from_employee = -net

    if reimbursement_payback > 0 and from_employee > 0:
        from_employee = max(0.0, from_employee - min(from_employee, reimbursement_payback))

    return {
        'live_balance': live_balance,
        'from_employee': from_employee,
        'total_amount_given': total_amount_given,
        'total_amount_spent': total_amount_spent,
    }
