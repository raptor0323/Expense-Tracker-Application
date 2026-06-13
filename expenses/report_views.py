import csv
import datetime
from django.shortcuts import render
from django.db.models import Sum, Q, F, Count
from django.db.models.functions import TruncMonth
from django.http import HttpResponse
from .models import Expense, Payment, PettyCash, Account, AccountTransfer, ExpenseCategory
import openpyxl
from openpyxl.utils import get_column_letter

# Helper for date filtering
def get_date_filtered_queryset(queryset, request, date_field='created_at'):
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    year = request.GET.get('year')
    
    if start_date:
        queryset = queryset.filter(**{f'{date_field}__gte': start_date})
    if end_date:
        queryset = queryset.filter(**{f'{date_field}__lte': end_date})
    if year:
        queryset = queryset.filter(**{f'{date_field}__year': year})
        
    return queryset

def profit_report(request):
    """
    A) Profit Summary Report
    """
    # Base QuerySets
    payments = Payment.objects.all()
    expenses = Expense.objects.all()
    
    # Apply Filters
    payments = get_date_filtered_queryset(payments, request, 'created_at')
    expenses = get_date_filtered_queryset(expenses, request, 'created_at')
    
    # 1. Totals
    total_revenue = payments.aggregate(t=Sum('amount'))['t'] or 0
    total_expense = sum(e.total() for e in expenses)
    
    profit = total_revenue - total_expense
    profit_percentage = (profit / total_revenue * 100) if total_revenue > 0 else 0
    
    # 2. Monthly Data
    monthly_revenue = payments.annotate(month=TruncMonth('created_at')).values('month').annotate(total=Sum('amount'))
    rev_map = {entry['month'].strftime('%Y-%m') if entry['month'] else 'Unknown': float(entry['total']) for entry in monthly_revenue}
    
    exp_map = {}
    for e in expenses:
        m_str = e.created_at.strftime('%Y-%m')
        exp_map[m_str] = exp_map.get(m_str, 0) + float(e.total())
        
    # Merge
    all_months = sorted(set(list(rev_map.keys()) + list(exp_map.keys())))
    
    chart_labels = []
    chart_revenue = []
    chart_expense = []
    chart_profit = []
    chart_margin = []
    
    for m in all_months:
        r = rev_map.get(m, 0)
        e = exp_map.get(m, 0)
        p = r - e
        margin = (p / r * 100) if r > 0 else 0
        
        chart_labels.append(m)
        chart_revenue.append(r)
        chart_expense.append(e)
        chart_profit.append(p)
        chart_margin.append(margin)

    # Ensure at least 2 points for a line to show
    if len(chart_labels) == 1:
        chart_labels.insert(0, 'Start')
        chart_revenue.insert(0, 0)
        chart_expense.insert(0, 0)
        chart_profit.insert(0, 0)
        chart_margin.insert(0, 0)
        
    context = {
        'total_revenue': total_revenue,
        'total_expense': total_expense,
        'profit': profit,
        'profit_percentage': profit_percentage,
        'chart_labels': chart_labels,
        'chart_revenue': chart_revenue,
        'chart_expense': chart_expense,
        'chart_profit': chart_profit,
        'chart_margin': chart_margin,
        'years': [str(y.year) for y in Expense.objects.dates('created_at', 'year').distinct()],
        'selected_year': request.GET.get('year'),
    }
    
    if request.GET.get('export') == 'csv':
        return export_profit_csv(chart_labels, chart_revenue, chart_expense, chart_profit)
    elif request.GET.get('export') == 'excel':
        return export_profit_excel(chart_labels, chart_revenue, chart_expense, chart_profit)
        
    return render(request, 'expenses/reports/profit_report.html', context)

def export_profit_excel(labels, revenue, expense, profit):
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename=profit_report.xlsx'
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Profit Report"
    
    headers = ['Month', 'Revenue', 'Expense', 'Profit']
    ws.append(headers)
    for i in range(len(labels)):
        ws.append([labels[i], revenue[i], expense[i], profit[i]])
        
    wb.save(response)
    return response

def export_profit_csv(labels, revenue, expense, profit):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename=profit_report.csv'
    writer = csv.writer(response)
    writer.writerow(['Month', 'Revenue', 'Expense', 'Profit'])
    for i in range(len(labels)):
        writer.writerow([labels[i], revenue[i], expense[i], profit[i]])
    return response


def petty_cash_report(request):
    """
    C) Petty Cash Report
    """
    from .utils import PETTY_CASH_POOL_NAME
    qs = PettyCash.objects.exclude(employee_name=PETTY_CASH_POOL_NAME).order_by('-date_given')
    
    # Filters
    qs = get_date_filtered_queryset(qs, request, 'date_given')
    
    source_account_id = request.GET.get('account')
    if source_account_id:
        qs = qs.filter(account_id=source_account_id)
        
    purpose_filter = request.GET.get('purpose')
    if purpose_filter:
        qs = qs.filter(purpose__icontains=purpose_filter)
        
    # Aggregates
    total_given = qs.aggregate(Sum('amount_given'))['amount_given__sum'] or 0
    total_spent = qs.aggregate(Sum('amount_spent'))['amount_spent__sum'] or 0
    
    from .utils import get_petty_cash_totals
    totals = get_petty_cash_totals()
    total_balance = totals['live_balance']
    from_employee_account = totals['from_employee']
    
    context = {
        'petty_cash_list': qs,
        'total_given': total_given,
        'total_spent': total_spent,
        'total_balance': total_balance,
        'accounts': Account.objects.all(),
        'years': [str(y.year) for y in PettyCash.objects.dates('date_given', 'year').distinct()],
        'selected_year': request.GET.get('year'),
        'selected_account_id': int(source_account_id) if source_account_id and source_account_id.isdigit() else None,
        'selected_purpose': purpose_filter,
    }
    
    if request.GET.get('export') == 'csv':
         return export_petty_cash_csv(qs)
    elif request.GET.get('export') == 'excel':
         return export_petty_cash_excel(qs)

    return render(request, 'expenses/reports/petty_cash_report.html', context)

def export_petty_cash_excel(queryset):
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename=petty_cash_report.xlsx'
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Petty Cash"
    
    headers = ['Date Given', 'Employee', 'Purpose', 'Source Account', 'Given', 'Spent', 'Balance', 'Notes']
    ws.append(headers)
    for pc in queryset:
        ws.append([
            pc.date_given,
            pc.employee_name,
            pc.purpose,
            pc.account.name if pc.account else '-',
            pc.amount_given,
            pc.amount_spent,
            pc.balance,
            pc.notes
        ])
    wb.save(response)
    return response

def export_petty_cash_csv(queryset):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename=petty_cash_report.csv'
    writer = csv.writer(response)
    writer.writerow(['Date Given', 'Employee', 'Purpose', 'Source Account', 'Given', 'Spent', 'Balance', 'Notes'])
    for pc in queryset:
        writer.writerow([
            pc.date_given,
            pc.employee_name,
            pc.purpose,
            pc.account.name if pc.account else '-',
            pc.amount_given,
            pc.amount_spent,
            pc.balance,
            pc.notes
        ])
    return response


def account_report(request):
    """
    D) Account-wise Report
    """
    accounts = Account.objects.all()
    account_stats = []
    
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    year = request.GET.get('year')
    
    for acc in accounts:
        # Transfers to this account (Added)
        transfers = acc.transfers.all()
        transfers = get_date_filtered_queryset(transfers, request, 'created_at')
        total_added = transfers.aggregate(Sum('amount'))['amount__sum'] or 0
        
        # Expenses from this account
        expenses = acc.expenses.all()
        expenses = get_date_filtered_queryset(expenses, request, 'created_at')
        
        direct_exp_sum = expenses.aggregate(Sum('amount'))['amount__sum'] or 0
        
        pcs = acc.petty_cash_issued.all() 
        pcs = get_date_filtered_queryset(pcs, request, 'date_given')
        pc_issued_sum = pcs.aggregate(Sum('amount_given'))['amount_given__sum'] or 0
        
        total_outflow = direct_exp_sum + pc_issued_sum
        
        account_stats.append({
            'account': acc,
            'total_added': total_added,
            'total_expenses': total_outflow,
            'current_balance': acc.balance
        })
        
    context = {
        'account_stats': account_stats,
        'years': [str(y.year) for y in AccountTransfer.objects.dates('created_at', 'year').distinct()],
        'selected_year': request.GET.get('year'),
    }
    
    if request.GET.get('export') == 'csv':
        return export_account_csv(account_stats)
    elif request.GET.get('export') == 'excel':
        return export_account_excel(account_stats)

    return render(request, 'expenses/reports/account_report.html', context)

def export_account_excel(stats):
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename=account_report.xlsx'
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Account Report"
    
    headers = ['Account Name', 'Total Added (Period)', 'Total Outflow (Period)', 'Current Balance']
    ws.append(headers)
    for item in stats:
        ws.append([
            item['account'].name,
            item['total_added'],
            item['total_expenses'],
            item['current_balance']
        ])
    wb.save(response)
    return response

def export_account_csv(stats):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename=account_report.csv'
    writer = csv.writer(response)
    writer.writerow(['Account Name', 'Total Added (Period)', 'Total Outflow (Period)', 'Current Balance'])
    for item in stats:
        writer.writerow([
            item['account'].name,
            item['total_added'],
            item['total_expenses'],
            item['current_balance']
        ])
    return response


def category_expense_report(request):
    """
    E) Category-wise Expense Report
    """
    categories = ExpenseCategory.objects.all()
    expenses = Expense.objects.all()
    
    # Filters
    expenses = get_date_filtered_queryset(expenses, request, 'created_at')
    
    cat_id = request.GET.get('category')
    if cat_id:
        expenses = expenses.filter(category_id=cat_id)
        
    category_data = {}
    for c in categories:
        category_data[c.name] = 0
    
    total_period_expense = 0
    
    for e in expenses:
        amt = float(e.total())
        c_name = e.category.name if e.category else "Uncategorized"
        category_data[c_name] = category_data.get(c_name, 0) + amt
        total_period_expense += amt
        
    report_list = []
    for name, amount in category_data.items():
        if amount > 0:
            percent = (amount / total_period_expense * 100) if total_period_expense > 0 else 0
            report_list.append({
                'name': name,
                'amount': amount,
                'percent': percent
            })
            
    report_list.sort(key=lambda x: x['amount'], reverse=True)
    
    context = {
        'report_list': report_list,
        'total_expense': total_period_expense,
        'categories': categories,
         'years': [str(y.year) for y in Expense.objects.dates('created_at', 'year').distinct()],
         'selected_year': request.GET.get('year'),
         'selected_category_id': int(cat_id) if cat_id and cat_id.isdigit() else None,
    }
    
    if request.GET.get('export') == 'csv':
        return export_category_csv(report_list)
    elif request.GET.get('export') == 'excel':
        return export_category_excel(report_list)

    return render(request, 'expenses/reports/category_expense_report.html', context)

def export_category_excel(data):
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename=category_expense_report.xlsx'
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Category Expenses"
    
    headers = ['Category', 'Amount', 'Percentage']
    ws.append(headers)
    for item in data:
        ws.append([item['name'], item['amount'], f"{item['percent']:.2f}%"])
    wb.save(response)
    return response

def export_category_csv(data):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename=category_expense_report.csv'
    writer = csv.writer(response)
    writer.writerow(['Category', 'Amount', 'Percentage'])
    for item in data:
        writer.writerow([item['name'], item['amount'], f"{item['percent']:.2f}%"])
    return response


def transfer_history_report(request):
    """
    F) Transfer History Report
    """
    transfers = AccountTransfer.objects.all().order_by('-created_at')
    
    # Filters
    transfers = get_date_filtered_queryset(transfers, request, 'created_at')
    
    acc_id = request.GET.get('account')
    if acc_id:
        transfers = transfers.filter(account_id=acc_id)
        
    context = {
        'transfers': transfers,
        'accounts': Account.objects.all(),
        'years': [str(y.year) for y in AccountTransfer.objects.dates('created_at', 'year').distinct()],
        'selected_year': request.GET.get('year'),
        'selected_account_id': int(acc_id) if acc_id and acc_id.isdigit() else None,
    }
    
    if request.GET.get('export') == 'csv':
        return export_transfer_csv(transfers)
    elif request.GET.get('export') == 'excel':
        return export_transfer_excel(transfers)

    return render(request, 'expenses/reports/transfer_history_report.html', context)

def export_transfer_excel(queryset):
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename=transfer_history.xlsx'
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Transfers"
    
    headers = ['Date', 'To Account', 'Amount', 'Description']
    ws.append(headers)
    for t in queryset:
        created_at_naive = t.created_at.replace(tzinfo=None) if t.created_at else ''
        ws.append([created_at_naive, t.account.name, t.amount, t.description])
    wb.save(response)
    return response

def export_transfer_csv(queryset):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename=transfer_history.csv'
    writer = csv.writer(response)
    writer.writerow(['Date', 'To Account', 'Amount', 'Description'])
    for t in queryset:
        writer.writerow([t.created_at, t.account.name, t.amount, t.description])
    return response

