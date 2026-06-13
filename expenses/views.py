from django.shortcuts import render, redirect, get_object_or_404
from django.core.paginator import Paginator
from django.db.models import Sum, Q
from django.db import transaction
from django.http import HttpResponse
from django.contrib import messages
from .models import Expense, Payment, TotalPayments, Account, AccountTransfer, ExpenseCategory, PettyCash
from .forms import PaymentForm, AccountTransferForm, PettyCashForm, AccountTransferForm, SimpleExpenseForm, ExpenseForm
import csv
from datetime import datetime
from django.db.models import Sum
from django.db.models import Sum
from django.db.models.functions import TruncMonth
from django.core.management import call_command
from io import StringIO
import json

def dashboard(request):
    # Filters
    start_date = request.GET.get("start_date")
    end_date = request.GET.get("end_date")
    category = request.GET.get("category")
    year = request.GET.get("year")

    expenses = Expense.objects.all()

    # Apply filters
    if start_date:
        expenses = expenses.filter(created_at__date__gte=start_date)
    if end_date:
        expenses = expenses.filter(created_at__date__lte=end_date)

    # Filter by category
    if category:
        cat_obj = ExpenseCategory.objects.filter(name__iexact=category).first()
        if cat_obj:
            expenses = expenses.filter(category=cat_obj)

    # Filter by year
    if year:
        expenses = expenses.filter(created_at__year=year)

    # ---- FIXED CATEGORY SYSTEM ----
    allowed_categories = ["Rent", "Salary", "Tea", "Jar", "Light_Bill", "Other"]

    dashboard_data = []
    for cat_name in allowed_categories:
        cat_obj = ExpenseCategory.objects.filter(name__iexact=cat_name).first()

        amount = 0
        count = 0

        if cat_obj:
            amount = expenses.filter(category=cat_obj).aggregate(t=Sum("amount"))["t"] or 0
            count = expenses.filter(category=cat_obj).count()

        dashboard_data.append({
            "name": cat_name,
            "total": float(amount),
            "count": count
        })

    # ---- TOTAL EXPENSE ----
    total_expense = sum(item["total"] for item in dashboard_data)

    # ---- PIE CHART DATA ----
    pie_labels = allowed_categories
    pie_data = [item["total"] for item in dashboard_data]

    # ---- MONTHLY EXPENSES ----
    try:
        monthly_exp_qs = expenses.annotate(
            month=TruncMonth("created_at")
        ).values("month").annotate(
            expense=Sum("amount")
        ).order_by("month")
    except:
        monthly_exp_qs = []

    monthly_expenses = []
    for row in monthly_exp_qs:
        m = row["month"]
        if hasattr(m, "strftime"):
            m = m.strftime("%Y-%m")
        monthly_expenses.append({
            "month": m,
            "expense": float(row["expense"] or 0)
        })

    # ---- MONTHLY PAYMENTS ----
    try:
        monthly_pay_qs = Payment.objects.annotate(
            month=TruncMonth("created_at")
        ).values("month").annotate(
            payment=Sum("amount")
        ).order_by("month")
    except:
        monthly_pay_qs = []

    monthly_payments = {}
    for row in monthly_pay_qs:
        m = row["month"]
        if hasattr(m, "strftime"):
            m = m.strftime("%Y-%m")
        monthly_payments[m] = float(row["payment"] or 0)

    # ---- MERGE MONTHLY EXPENSE + PAYMENT ----
    merged = {}
    for row in monthly_expenses:
        merged[row["month"]] = {
            "expense": row["expense"],
            "payment": 0
        }

    for m, p in monthly_payments.items():
        if m in merged:
            merged[m]["payment"] = p
        else:
            merged[m] = {"expense": 0, "payment": p}

    # ---- Convert to list for charts ----
    monthly = []
    for m, values in sorted(merged.items()):
        monthly.append({
            "month": m,
            "expense": values["expense"],
            "payment": values["payment"]
        })

    # ---- IF NO MONTHLY DATA → SEND EMPTY SAFE DATA ----
    if not monthly:
        monthly = [{
            "month": "No Data",
            "expense": 0,
            "payment": 0
        }]

    # ----------------------------------------------------------------
    # ⭐⭐ CLEAN 2-BAR MONTHLY CHART DATA ⭐⭐
    # ----------------------------------------------------------------
    monthly_bars = []
    for row in monthly:
        monthly_bars.append({
            "month": row["month"],
            "expense": row["expense"],
            "revenue": row["payment"],
        })

    # ----------------------------------------------------------------
    # ⭐⭐ FIXED — PAYMENT POOL LOGIC OUTSIDE LOOP ⭐⭐
    # ----------------------------------------------------------------
    # Total payments ever received
    payments_sum = Payment.objects.aggregate(total=Sum("amount"))["total"] or 0

    # Money moved OUT to Office / Mam accounts
    transfers_out = AccountTransfer.objects.aggregate(total=Sum("amount"))["total"] or 0

    # Revenue NEVER decreases
    revenue = float(payments_sum)

    # Total payment pool = revenue - transfers only
    total_payments_amount = payments_sum - transfers_out
    if total_payments_amount < 0:
        total_payments_amount = 0

    total_payments_amount = float(total_payments_amount)

    # ---- Accounts ----
    accounts = Account.objects.all().order_by("name")

    # ---- Years ----
    years = [y.year for y in Expense.objects.dates("created_at", "year")]

    # ---- Petty Cash ----
    from .utils import get_petty_cash_totals
    totals = get_petty_cash_totals()
    
    petty_cash_balance = totals['live_balance']
    from_employee_account = totals['from_employee']
    petty_cash_total = totals['total_amount_given']
    petty_cash_spent = totals['total_amount_spent']

    return render(request, "expenses/dashboard.html", {
        "dashboard_data": dashboard_data,
        "pie_labels": pie_labels,
        "pie_data": pie_data,
        "monthly": monthly,
        "monthly_bars": monthly_bars,
        "total_expense": total_expense,
        "total_payments_amount": total_payments_amount,
        "total_payments_count": Payment.objects.count(),
        "revenue": revenue,
        "petty_cash_total": petty_cash_total,
        "petty_cash_spent": petty_cash_spent,
        "petty_cash_balance": float(petty_cash_balance),
        "from_employee_account": float(from_employee_account),
        "accounts": accounts,
        "years": years,
        "categories": allowed_categories,
    })


def add_expense(request):
    """Add expense with optional account deduction"""
    if request.method == 'POST':
        form = SimpleExpenseForm(request.POST)
        if form.is_valid():
            expense = form.save(commit=False)

            # -------------------------------
            # CATEGORY → MODEL FIELD MAPPING
            # -------------------------------
            category_map = {
                'rent': 'rent',
                'salary': 'salary',
                'light bill': 'light_bill',
                'tea': 'tea',
                'other': 'other',
            }

            selected_category = expense.category.name.lower()

            # Put amount into correct dashboard field
            if selected_category in category_map:
                setattr(expense, category_map[selected_category], expense.amount)

            expense.save()
            # Signal will handle account deduction
            messages.success(request, f"✅ Expense of ₹{expense.amount} recorded")
            return redirect('expense_list')
        else:

            # Show specific error in the toast
            error_msg = "Please correct the errors below"
            if form.non_field_errors():
                error_msg = form.non_field_errors()[0]
            else:
                # Get the first field error
                for field in form:
                    if field.errors:
                        error_msg = f"{field.label}: {field.errors[0]}"
                        break
            messages.error(request, error_msg)
    else:
        form = SimpleExpenseForm()

    categories = ExpenseCategory.objects.all()
    accounts = Account.objects.all()

    return render(request, 'expenses/add_expense.html', {
        'form': form,
        'categories': categories,
        'accounts': accounts,
        'use_simple_form': True,
    })


def expense_list(request):
    search = request.GET.get('search', '')
    # Default to newest first
    sort = request.GET.get('sort', '-created_at')
    expenses = Expense.objects.all()

    if search:
        # Search across textual fields and related category/account names
        expenses = expenses.filter(
            Q(description__icontains=search) |
            Q(other_note__icontains=search) |
            Q(category__name__icontains=search) |
            Q(account__name__icontains=search)
        )

    # Only allow ordering by a safe set of fields to avoid injection or errors
    allowed_sorts = ['created_at', '-created_at', 'rent', '-rent', 'salary', '-salary', 'utilities', '-utilities', 'tea', '-tea', 'light_bill', '-light_bill', 'other', '-other', 'sponsorship', '-sponsorship', 'amount', '-amount']
    if sort not in allowed_sorts:
        sort = '-created_at'
    expenses = expenses.order_by(sort)
    
    # Calculate total for the current filtered set
    total_amount = sum(e.total() for e in expenses)

    paginator = Paginator(expenses, 10)
    page = request.GET.get('page')
    expenses_page = paginator.get_page(page)
    
    return render(request, 'expenses/expense_list.html', {
        'expenses': expenses_page, 
        'search': search, 
        'sort': sort,
        'total_amount': total_amount
    })


def edit_expense(request, id):
    expense = get_object_or_404(Expense, id=id)
    if request.method == 'POST':
        form = ExpenseForm(request.POST, instance=expense)
        if form.is_valid():
            form.save()
            messages.success(request, 'Expense updated successfully.')
            return redirect('expense_list')
    else:
        form = ExpenseForm(instance=expense)
    return render(request, 'expenses/edit_expense.html', {'form': form, 'expense': expense})


def delete_expense(request, id):
    expense = get_object_or_404(Expense, id=id)

    if request.method == 'POST':
        expense.delete()
        messages.success(request, 'Expense deleted successfully.')
        return redirect('expense_list')
    # simple GET -> confirm page or redirect; we'll perform deletion via POST from JS-confirm
    expense.delete()
    messages.success(request, 'Expense deleted successfully.')
    return redirect('expense_list')

def report(request):
    try:
        month = request.GET.get('month')
        year = request.GET.get('year')
        
        # 1. Base QuerySets
        expenses = Expense.objects.all()
        payments = Payment.objects.all()
        
        # 2. Apply Filters
        if year:
            expenses = expenses.filter(created_at__year=year)
            payments = payments.filter(created_at__year=year)
        if month:
            expenses = expenses.filter(created_at__month=month)
            payments = payments.filter(created_at__month=month)
            
        # 3. Calculate Totals via Python to handle legacy data (e.total())
        # Expense.amount might be null for old records, so e.total() is safer.
        total_expense = sum(e.total() for e in expenses)
        total_revenue = payments.aggregate(t=Sum('amount'))['t'] or 0
        
        net_savings = total_revenue - total_expense
        if total_revenue > 0:
            profit_margin = (net_savings / total_revenue) * 100
        else:
            profit_margin = 0
            
        # 4. Prepare Category Breakdown (Using Dynamic Categories)
        all_categories = ExpenseCategory.objects.all()
        report_data = {c.name: 0 for c in all_categories}
        report_data['Uncategorized'] = 0
        
        for e in expenses:
            amt = float(e.total())
            if e.category:
                c_name = e.category.name
                report_data[c_name] = report_data.get(c_name, 0) + amt
            else:
                report_data['Uncategorized'] += amt
        
        # Clean up zero entries if desired, or keep them to show available categories
        if report_data['Uncategorized'] == 0:
            del report_data['Uncategorized']
        
        # 5. Financial Trend Data (Monthly)
        # We need to iterate for Expenses to use e.total() correctly if 'amount' is missing
        exp_map = {}
        for e in expenses:
            m_str = e.created_at.strftime('%Y-%m')
            exp_map[m_str] = exp_map.get(m_str, 0) + float(e.total())

        # Revenue by month (Payment has reliable amount field)
        # We can still use DB aggregation for this
        pay_monthly = payments.annotate(m=TruncMonth('created_at')).values('m').annotate(sum=Sum('amount')).order_by('m')
        pay_map = {item['m'].strftime('%Y-%m') if hasattr(item['m'], 'strftime') else str(item['m'])[:7]: item['sum'] for item in pay_monthly}
        
        # Merge for Chart
        all_months = sorted(set(list(exp_map.keys()) + list(pay_map.keys())))
        
        trend_labels = []
        trend_expense = []
        trend_revenue = []
        
        for m in all_months:
            trend_labels.append(m)
            trend_expense.append(float(exp_map.get(m, 0)))
            trend_revenue.append(float(pay_map.get(m, 0)))

        # Ensure line shows even for single month data
        if len(trend_labels) == 1:
            trend_labels.insert(0, 'Start')
            trend_expense.insert(0, 0)
            trend_revenue.insert(0, 0)
            
        # 6. Dropdowns
        months = [str(i) for i in range(1, 13)]
        years = Expense.objects.dates('created_at', 'year').distinct()
        years = [str(y.year) for y in years]
        
        return render(request, 'expenses/report.html', {
            'report_data': report_data,
            'months': months,
            'years': years,
            'selected_month': month,
            'selected_year': year,
            'expenses': expenses,
            # New Context
            'total_expense': total_expense,
            'total_revenue': total_revenue,
            'net_savings': net_savings,
            'profit_margin': profit_margin,
            'trend_labels': trend_labels,
            'trend_expense': trend_expense,
            'trend_revenue': trend_revenue,
        })
    except Exception as e:
        print(f"Error in report view: {e}")
        # In production, show a nice error. For debugging:
        return HttpResponse(f"Error generating report: {e}")
    paginator = Paginator(expenses, 10)
    page = request.GET.get('page')
    expenses_page = paginator.get_page(page)
    return render(request, 'expenses/expense_list.html', {'expenses': expenses_page, 'search': search, 'sort': sort})

def export_expenses(request):
    # Default export uses the expense export CSV (legacy / convenient)
    return export_expense_report(request)


def reports_index(request):
    # Simple index page with options for Expense Report and Payment Report
    return render(request, 'expenses/reports_index.html')


def export_expense_report(request):
    # Export expenses as CSV (can be extended to Excel/PDF)
    expenses = Expense.objects.all()
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename=expense_report.csv'
    writer = csv.writer(response)
    writer.writerow(['Rent','Salary','Utilities','Other','Other Note','Sponsorship','Total','Created At'])
    for e in expenses:
        writer.writerow([e.rent, e.salary, e.utilities, e.other, e.other_note, e.sponsorship, e.total(), e.created_at])
    return response


def export_payment_report(request):
    # Export payments as CSV
    payments = Payment.objects.all()
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename=payment_report.csv'
    writer = csv.writer(response)
    writer.writerow(['Name','For What','Amount','Payment Mode','Note','Created At'])
    for p in payments:
        writer.writerow([p.name, p.for_what, p.amount, p.payment_mode, p.note, p.created_at])
    return response


def payment_report_view(request):
    # Render a simple payment report UI (list + totals)
    search = request.GET.get('search', '')
    payments = Payment.objects.all()
    if search:
        payments = payments.filter(
            Q(name__icontains=search) |
            Q(for_what__icontains=search) |
            Q(payment_mode__icontains=search) |
            Q(note__icontains=search)
        )
    total_amount = payments.aggregate(Sum('amount'))['amount__sum'] or 0
    return render(request, 'expenses/payment_report.html', {'payments': payments, 'total_amount': total_amount})

def add_payment(request):
    if request.method == 'POST':
        form = PaymentForm(request.POST)
        if form.is_valid():
            payment = form.save()
            messages.success(request, f'Payment of ₹{payment.amount} added successfully!')
            return redirect('payment_list')
    else:
        form = PaymentForm()
    return render(request, 'expenses/add_payment.html', {'form': form})

def payment_list(request):
    search = request.GET.get('search', '')
    sort = request.GET.get('sort', '-created_at')
    
    payments = Payment.objects.all()
    
    if search:
        payments = payments.filter(
            Q(name__icontains=search) |
            Q(for_what__icontains=search) |
            Q(payment_mode__icontains=search) |
            Q(note__icontains=search)
        )
    
    payments = payments.order_by(sort)
    
    # Calculate total amount for the current filtered results
    total_amount = payments.aggregate(Sum('amount'))['amount__sum'] or 0
    
    paginator = Paginator(payments, 10)
    page = request.GET.get('page')
    payments_page = paginator.get_page(page)
    
    return render(request, 'expenses/payment_list.html', {
        'payments': payments_page, 
        'search': search, 
        'sort': sort,
        'total_amount': total_amount
    })


def edit_payment(request, id):
    payment = get_object_or_404(Payment, id=id)
    if request.method == 'POST':
        form = PaymentForm(request.POST, instance=payment)
        if form.is_valid():
            form.save()
            messages.success(request, 'Payment updated successfully.')
            return redirect('payment_list')
    else:
        form = PaymentForm(instance=payment)
    return render(request, 'expenses/edit_payment.html', {'form': form, 'payment': payment})


def delete_payment(request, id):
    payment = get_object_or_404(Payment, id=id)
    if request.method == 'POST':
        payment.delete()
        messages.success(request, 'Payment deleted successfully.')
        return redirect('payment_list')
    payment.delete()
    messages.success(request, 'Payment deleted successfully.')
    return redirect('payment_list')


def add_petty_cash(request):
    if request.method == 'POST':
        form = PettyCashForm(request.POST)
        if form.is_valid():
            is_reimbursement = request.POST.get('is_reimbursement') == 'on'
            amount_given = form.cleaned_data.get('amount_given') or 0
            
            if is_reimbursement:
                from .utils import get_petty_cash_totals
                totals = get_petty_cash_totals()
                if float(amount_given) > totals['live_balance']:
                    form.add_error('amount_given', f"Insufficient petty cash balance (Available: ₹{totals['live_balance']}) for reimbursement.")
                    return render(request, 'expenses/add_petty_cash.html', {'form': form})
            
            petty_cash = form.save(commit=False)
            
            if is_reimbursement:
                if petty_cash.notes:
                    petty_cash.notes += "\n[REIMBURSEMENT]"
                else:
                    petty_cash.notes = "[REIMBURSEMENT]"
            
            petty_cash.save()
            
            # Account deduction is handled by signals.py
            account = petty_cash.account
            amount = petty_cash.amount_given or 0
            
            messages.success(request, f'Petty cash of ₹{amount} issued to {account.name if account else "employee"} successfully.')
            return redirect('petty_cash_list')
    else:
        form = PettyCashForm()
    return render(request, 'expenses/add_petty_cash.html', {'form': form})


def petty_cash_list(request):
    search = request.GET.get('search', '')
    sort = request.GET.get('sort', '-date_given')

    from .utils import PETTY_CASH_POOL_NAME
    petty_cash = PettyCash.objects.exclude(employee_name=PETTY_CASH_POOL_NAME)

    if search:
        petty_cash = petty_cash.filter(
            Q(employee_name__icontains=search) |
            Q(purpose__icontains=search)
        )

    if sort:
        petty_cash = petty_cash.order_by(sort)

    from .utils import get_petty_cash_totals
    totals = get_petty_cash_totals()
    
    total_amount = totals['total_amount_given']
    total_spent = totals['total_amount_spent']
    total_balance = totals['live_balance']
    from_employee_account = totals['from_employee']

    paginator = Paginator(petty_cash, 10)
    page = request.GET.get('page')
    petty_cash_page = paginator.get_page(page)

    return render(request, 'expenses/petty_cash_list.html', {
        'petty_cash': petty_cash_page,
        'search': search,
        'sort': sort,
        'total_amount': total_amount,
        'total_spent': total_spent,
        'total_balance': total_balance,
        'from_employee_account': from_employee_account
    })


# ============================================================================
# ACCOUNT TRANSFER VIEWS
# ============================================================================

def transfer_to_account(request):
	"""View to transfer money from TotalPayments pool to an Account."""
	if request.method == 'POST':
		form = AccountTransferForm(request.POST)
		if form.is_valid():
			transfer = form.save()
			messages.success(request, f"Successfully transferred ₹{transfer.amount} to {transfer.account.name} account")
			return redirect('account_transfer')
		else:
			messages.error(request, "Please correct the errors below")
	else:
		form = AccountTransferForm()

	# Get TotalPayments and all accounts
	total_payments = TotalPayments.objects.get_or_create(pk=1)[0]
	accounts = Account.objects.all().order_by('name')
	
	# Get recent transfers
	recent_transfers = AccountTransfer.objects.all()[:10]

	return render(request, 'expenses/transfer_to_account.html', {
		'form': form,
		'total_payments': total_payments,
		'accounts': accounts,
		'recent_transfers': recent_transfers,
	})


def account_list(request):
	"""View to list all accounts and their balances."""
	accounts = Account.objects.all().order_by('name')
	total_payments = TotalPayments.objects.get_or_create(pk=1)[0]
	
	return render(request, 'expenses/account_list.html', {
		'accounts': accounts,
		'total_payments': total_payments,
	})


def delete_transfer(request, id):
	"""Delete an AccountTransfer."""
	transfer = get_object_or_404(AccountTransfer, id=id)
	account_name = transfer.account.name
	amount = transfer.amount
	transfer.delete()
	messages.success(request, f"Transfer of ₹{amount} to {account_name} has been deleted")
	return redirect('account_transfer')


def edit_petty_cash(request, id):
	"""Edit a Petty Cash record."""
	petty_cash = get_object_or_404(PettyCash, id=id)
	if request.method == 'POST':
		form = PettyCashForm(request.POST, instance=petty_cash)
		if form.is_valid():
			form.save()
			messages.success(request, f"Petty cash record for {petty_cash.employee_name} updated successfully")
			return redirect('petty_cash_list')
	else:
		form = PettyCashForm(instance=petty_cash)
	
	return render(request, 'expenses/edit_petty_cash.html', {
		'form': form,
		'petty_cash': petty_cash,
	})


def delete_petty_cash(request, id):
	"""Delete a Petty Cash record."""
	petty_cash = get_object_or_404(PettyCash, id=id)
	employee_name = petty_cash.employee_name
	petty_cash.delete()
	messages.success(request, f"Petty cash record for {employee_name} deleted successfully")
	return redirect('petty_cash_list')


def export_petty_cash(request):
    """Export Petty Cash records as CSV."""
    from .utils import PETTY_CASH_POOL_NAME
    records = PettyCash.objects.exclude(employee_name=PETTY_CASH_POOL_NAME).order_by('-date_given')
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename=petty_cash_report.csv'
    writer = csv.writer(response)
    writer.writerow(['Employee Name', 'Purpose', 'Amount Given', 'Amount Spent', 'Balance', 'Date Given', 'Account Source', 'Notes'])
    for r in records:
        account_name = r.account.name if r.account else "N/A"
        writer.writerow([r.employee_name, r.purpose, r.amount_given, r.amount_spent, r.balance, r.date_given, account_name, r.notes])
    return response


def export_account_transfers(request):
    """Export Account Transfer history as CSV."""
    transfers = AccountTransfer.objects.all().order_by('-created_at')
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename=account_transfers_report.csv'
    writer = csv.writer(response)
    writer.writerow(['Target Account', 'Amount', 'Description', 'Date'])
    for t in transfers:
        writer.writerow([t.account.name, t.amount, t.description, t.created_at])
    return response


# ============================================================================
# DATABASE BACKUP & RESTORE
# ============================================================================

def database_management(request):
    """View to manage database backup and restore."""
    return render(request, 'expenses/database_management.html')

def download_backup(request):
    """Download a JSON backup of the entire database."""
    output = StringIO()
    try:
        # Dump data for the 'expenses', 'auth', and 'contenttypes' apps
        # We include auth so users are backed up too, but contenttypes is needed for FKs
        call_command('dumpdata', 'expenses', 'auth', 'contenttypes', indent=2, stdout=output)
        response = HttpResponse(output.getvalue(), content_type='application/json')
        filename = f"expense_manager_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        response['Content-Disposition'] = f'attachment; filename={filename}'
        return response
    except Exception as e:
        messages.error(request, f"Error generating backup: {e}")
        return redirect('database_management')

def restore_backup(request):
    """Restore the database from a JSON backup file."""
    if request.method == 'POST' and request.FILES.get('backup_file'):
        backup_file = request.FILES['backup_file']
        
        if not backup_file.name.endswith('.json'):
            messages.error(request, "Invalid file format. Please upload a .json file.")
            return redirect('database_management')

        try:
            import tempfile
            import os

            with tempfile.NamedTemporaryFile(delete=False, suffix='.json') as temp_file:
                for chunk in backup_file.chunks():
                    temp_file.write(chunk)
                temp_file_path = temp_file.name

            # Load the data
            call_command('loaddata', temp_file_path)
            
            # Cleanup temp file
            os.remove(temp_file_path)
            
            messages.success(request, "✅ Database restored successfully! All records and balances have been updated.")
        except Exception as e:
            messages.error(request, f"Error restoring database: {e}")
            
        return redirect('database_management')
    
    return redirect('database_management')


def delete_all_expenses(request):
    if request.method == 'POST':
        # Triggering individual deletes so signals fire properly to update balances
        for expense in Expense.objects.all():
            expense.delete()
        messages.success(request, "All expenses have been deleted.")
    return redirect('expense_list')

def delete_all_payments(request):
    if request.method == 'POST':
        for payment in Payment.objects.all():
            payment.delete()
        messages.success(request, "All payments have been deleted.")
    return redirect('payment_list')

def delete_all_petty_cash(request):
    if request.method == 'POST':
        for pc in PettyCash.objects.all():
            pc.delete()
        messages.success(request, "All petty cash records have been deleted.")
    return redirect('petty_cash_list')