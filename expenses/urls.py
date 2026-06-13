from django.urls import path
from . import views
from . import report_views

urlpatterns = [
    # Petty Cash URLs
    path('petty-cash/add/', views.add_petty_cash, name='add_petty_cash'),
    path('petty-cash/', views.petty_cash_list, name='petty_cash_list'),
    path('petty-cash/edit/<int:id>/', views.edit_petty_cash, name='edit_petty_cash'),
    path('petty-cash/delete/<int:id>/', views.delete_petty_cash, name='delete_petty_cash'),
    path('', views.dashboard, name='dashboard'),
    path('add/', views.add_expense, name='add_expense'),
    path('expenses/', views.expense_list, name='expense_list'),
    path('export/', views.export_expenses, name='export_expenses'),
    path('report/', views.report, name='report'),
    # New friendly route for expense report under reports/
    path('reports/expense/', views.report, name='report_expense'),
    path('reports/', views.reports_index, name='reports_index'),
    path('reports/expense/export/', views.export_expense_report, name='export_expense_report'),
    path('reports/payment/export/', views.export_payment_report, name='export_payment_report'),
    path('reports/payment/', views.payment_report_view, name='payment_report_view'),
    # Export Routes for Petty Cash & Transfers
    path('reports/petty-cash/export/', views.export_petty_cash, name='export_petty_cash'),
    path('reports/transfers/export/', views.export_account_transfers, name='export_account_transfers'),

    # New Report Views
    path('reports/profit/', report_views.profit_report, name='profit_report'),
    path('reports/petty-cash-report/', report_views.petty_cash_report, name='petty_cash_report'),
    path('reports/accounts/', report_views.account_report, name='account_report'),
    path('reports/category/', report_views.category_expense_report, name='category_expense_report'),
    path('reports/transfer-history/', report_views.transfer_history_report, name='transfer_history_report'),
    
    path('add-payment/', views.add_payment, name='add_payment'),
    path('payments/', views.payment_list, name='payment_list'),
    # Edit / Delete routes
    path('expense/edit/<int:id>/', views.edit_expense, name='edit_expense'),
    path('expense/delete/<int:id>/', views.delete_expense, name='delete_expense'),
    path('expense/delete-all/', views.delete_all_expenses, name='delete_all_expenses'),
    path('payment/edit/<int:id>/', views.edit_payment, name='edit_payment'),
    path('payment/delete/<int:id>/', views.delete_payment, name='delete_payment'),
    path('payment/delete-all/', views.delete_all_payments, name='delete_all_payments'),
    path('petty-cash/delete-all/', views.delete_all_petty_cash, name='delete_all_petty_cash'),
    # Account Transfer URLs
    path('transfer/', views.transfer_to_account, name='account_transfer'),
    path('transfer/delete/<int:id>/', views.delete_transfer, name='delete_transfer'),
    path('accounts/', views.account_list, name='account_list'),

    # Database Backup & Restore
    path('database/', views.database_management, name='database_management'),
    path('database/backup/', views.download_backup, name='download_backup'),
    path('database/restore/', views.restore_backup, name='restore_backup'),
]
