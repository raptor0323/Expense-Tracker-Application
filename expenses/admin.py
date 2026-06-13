from django.contrib import admin
from .models import Expense, Payment, PettyCash, TotalPayments, Account, AccountTransfer, ExpenseCategory

# Register your models here.

@admin.register(ExpenseCategory)
class ExpenseCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'created_at']
    search_fields = ['name']
    readonly_fields = ['created_at']

@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ['id', 'created_at', 'rent', 'salary', 'utilities', 'other', 'sponsorship', 'total']
    list_filter = ['created_at']
    search_fields = ['other_note', 'college_name', 'sponsorship_note']
    date_hierarchy = 'created_at'
    readonly_fields = ['created_at']

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['name', 'for_what', 'amount', 'payment_mode', 'created_at']
    list_filter = ['payment_mode', 'created_at']
    search_fields = ['name', 'for_what', 'note']
    date_hierarchy = 'created_at'
    readonly_fields = ['created_at']

@admin.register(PettyCash)
class PettyCashAdmin(admin.ModelAdmin):
    list_display = ['employee_name', 'amount_given', 'amount_spent', 'balance', 'purpose', 'date_given']
    list_filter = ['date_given']
    search_fields = ['employee_name', 'purpose', 'notes']
    date_hierarchy = 'date_given'
    readonly_fields = ['date_given']
    list_per_page = 20
    
@admin.register(TotalPayments)
class TotalPaymentsAdmin(admin.ModelAdmin):
    list_display = ['total_amount', 'updated_at']
    readonly_fields = ['updated_at', 'total_amount']
    fieldsets = (
        ('Pool Summary', {
            'fields': ('total_amount',)
        }),
        ('Information', {
            'fields': ('notes', 'updated_at')
        }),
    )

@admin.register(Account)
class AccountAdmin(admin.ModelAdmin):
    list_display = ['name', 'balance', 'updated_at']
    readonly_fields = ['created_at', 'updated_at']
    list_per_page = 20

@admin.register(AccountTransfer)
class AccountTransferAdmin(admin.ModelAdmin):
    list_display = ['account', 'amount', 'description', 'created_at']
    list_filter = ['account', 'created_at']
    search_fields = ['description', 'account__name']
    date_hierarchy = 'created_at'
    readonly_fields = ['created_at']
    list_per_page = 20

