from django import forms
from .models import Expense, Payment, PettyCash, AccountTransfer, Account, TotalPayments, ExpenseCategory
from .utils import get_petty_cash_pool_record


class ExpenseForm(forms.ModelForm):
    allowed_categories = ["Rent", "Salary", "Tea", "Jar", "Light_Bill", "Other"]

    class Meta:
        model = Expense
        fields = ['created_at', 'account', 'category', 'amount', 'description']
        widgets = {
            'created_at': forms.DateInput(format='%Y-%m-%d', attrs={'type': 'date', 'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg'}),
            'account': forms.Select(attrs={'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg'}),
            'category': forms.Select(attrs={'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg'}),
            'amount': forms.NumberInput(attrs={'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg','min':'0','step':'0.01'}),
            'description': forms.Textarea(attrs={'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg','rows': 3}),
        }

    use_petty_cash = forms.BooleanField(
        required=False,
        label='Pay from Petty Cash',
        widget=forms.CheckboxInput(attrs={'class': 'h-5 w-5 text-blue-600 border-gray-300 rounded'}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['category'].queryset = ExpenseCategory.objects.filter(name__in=self.allowed_categories)
        if self.instance and self.instance.pk and self.instance.petty_cash_id:
            self.initial['use_petty_cash'] = True

    def clean_amount(self):
        amount = self.cleaned_data.get('amount')
        if amount is not None and amount < 0:
            raise forms.ValidationError("Amount cannot be negative.")
        return amount

    def clean(self):
        cleaned_data = super().clean()
        account = cleaned_data.get('account')
        use_petty_cash = cleaned_data.get('use_petty_cash')
        amount = cleaned_data.get('amount')

        if not account and not use_petty_cash:
            raise forms.ValidationError("Please select either an account or petty cash.")
        
        if account and use_petty_cash:
            raise forms.ValidationError("Please select ONLY one: either Account OR Petty Cash, not both.")
        
        category = cleaned_data.get('category')
        if not category:
            raise forms.ValidationError("Please select an expense category.")

        if amount:
            if account:
                available = account.balance or 0
                if self.instance.pk and self.instance.account_id == account.id:
                    old_amt = self.instance.amount if self.instance.amount is not None else self.instance.total()
                    available += (old_amt or 0)

                if amount > available:
                    raise forms.ValidationError(
                        f"Insufficient funds in {account.name} account. Current Balance: ₹{account.balance} (Available: ₹{available})"
                    )

        return cleaned_data

    def save(self, commit=True):
        instance = super().save(commit=False)
        if self.cleaned_data.get('use_petty_cash'):
            instance.petty_cash = get_petty_cash_pool_record()
        else:
            instance.petty_cash = None
        if commit:
            instance.save()
            self.save_m2m()
        return instance

class PaymentForm(forms.ModelForm):
    class Meta:
        model = Payment
        fields = ['created_at', 'name', 'for_what', 'amount', 'payment_mode', 'note']
        widgets = {
            'created_at': forms.DateInput(format='%Y-%m-%d', attrs={
                'type': 'date',
                'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent transition duration-200'
            }),
            'name': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent transition duration-200',
                'placeholder': 'Enter name or payer'
            }),
            'for_what': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent transition duration-200',
                'placeholder': 'Purpose of payment (e.g., "Office rent", "Internet bill")'
            }),
            'amount': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent transition duration-200',
                'min': '0',
                'step': '0.01',
                'placeholder': '0.00'
            }),
            'payment_mode': forms.Select(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent transition duration-200'
            }),
            'note': forms.Textarea(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent transition duration-200',
                'rows': 3,
                'placeholder': 'Additional notes (optional)'
            }),
        }

    def clean_amount(self):
        amount = self.cleaned_data.get('amount')
        if amount is not None and amount < 0:
            raise forms.ValidationError("Amount cannot be negative.")
        return amount

class PettyCashForm(forms.ModelForm):
    class Meta:
        model = PettyCash
        fields = ['date_given', 'account', 'employee_name', 'amount_given', 'purpose', 'notes']
        widgets = {
            'date_given': forms.DateInput(format='%Y-%m-%d', attrs={
                'type': 'date',
                'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent transition duration-200'
            }),
            'account': forms.Select(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent transition duration-200'
            }),
            'employee_name': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent transition duration-200',
                'placeholder': 'Employee Name'
            }),
            'amount_given': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent transition duration-200',
                'min': 0,
                'placeholder': 'Amount to be given'
            }),
            'purpose': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent transition duration-200',
                'placeholder': 'Purpose of petty cash'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent transition duration-200',
                'rows': 3,
                'placeholder': 'Additional notes (optional)'
            }),
        }

    def clean_amount_given(self):
        amount = self.cleaned_data.get('amount_given')
        if amount is not None and amount < 0:
            raise forms.ValidationError("Amount cannot be negative.")
        return amount

    def clean(self):
        cleaned_data = super().clean()
        account = cleaned_data.get('account')
        amount_given = cleaned_data.get('amount_given')

        if account and amount_given:
            available = account.balance or 0
            if self.instance.pk and self.instance.account_id == account.id:
                old_amt = getattr(self.instance, 'amount_given', 0) or 0
                available += old_amt

            if amount_given > available:
                raise forms.ValidationError(f"Insufficient funds in {account.name} account. Current Balance: ₹{account.balance} (Available: ₹{available})")
        
        return cleaned_data


class AccountTransferForm(forms.ModelForm):
	"""Form to transfer money from TotalPayments pool to an Account."""
	class Meta:
		model = AccountTransfer
		fields = ['account', 'amount', 'description']
		widgets = {
			'account': forms.Select(attrs={
				'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent transition duration-200'
			}),
			'amount': forms.NumberInput(attrs={
				'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent transition duration-200',
				'min': '0',
				'step': '0.01',
				'placeholder': 'Amount to transfer'
			}),
			'description': forms.TextInput(attrs={
				'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent transition duration-200',
				'placeholder': 'Description (e.g., "Monthly allowance")'
			}),
		}


	def clean_amount(self):
		amount = self.cleaned_data.get('amount')
		if amount is not None and amount <= 0:
			raise forms.ValidationError("Amount must be greater than zero.")

		# Validate against TotalPayments available amount
		tp = TotalPayments.objects.get_or_create(pk=1)[0]
		available = tp.total_amount or 0
		if amount is not None and amount > available:
			raise forms.ValidationError(
				f"Cannot transfer ₹{amount}: only ₹{available} available in Total Payments pool."
			)
		return amount


class SimpleExpenseForm(forms.ModelForm):
    """Simplified form for redesigned Add Expense"""
    
    allowed_categories = ["Rent", "Salary", "Tea", "Jar", "Light_Bill", "Other"]

    class Meta:
        model = Expense
        fields = ['created_at', 'account', 'category', 'amount', 'description']
        widgets = {
            'created_at': forms.DateInput(format='%Y-%m-%d', attrs={'type': 'date', 'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg'}),
            'account': forms.Select(attrs={'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg'}),
            'category': forms.Select(attrs={'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg'}),
            'amount': forms.NumberInput(attrs={'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg','min':'0','step':'0.01'}),
            'description': forms.Textarea(attrs={'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg','rows': 3}),
        }

    use_petty_cash = forms.BooleanField(
        required=False,
        label='Pay from Petty Cash',
        widget=forms.CheckboxInput(attrs={'class': 'h-5 w-5 text-blue-600 border-gray-300 rounded'}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['category'].queryset = ExpenseCategory.objects.filter(name__in=self.allowed_categories)

    def clean_amount(self):
        amount = self.cleaned_data.get('amount')
        if amount is None or amount <= 0:
            raise forms.ValidationError("Amount must be greater than zero.")
        return amount

    def clean(self):
        cleaned_data = super().clean()
        account = cleaned_data.get('account')
        use_petty_cash = cleaned_data.get('use_petty_cash')
        amount = cleaned_data.get('amount')

        if not account and not use_petty_cash:
            raise forms.ValidationError("Please select either an account or petty cash.")
        
        if account and use_petty_cash:
            raise forms.ValidationError("Please select ONLY one: either Account OR Petty Cash, not both.")

        category = cleaned_data.get('category')
        if not category:
            raise forms.ValidationError("Please select an expense category.")

        if amount and account:
            available = account.balance or 0
            if self.instance.pk and self.instance.account_id == account.id:
                old_amt = self.instance.amount if self.instance.amount is not None else self.instance.total()
                available += (old_amt or 0)

            if amount > available:
                raise forms.ValidationError(
                    f"Insufficient funds in {account.name} account. Current Balance: ₹{account.balance} (Available: ₹{available})"
                )

        return cleaned_data

    def save(self, commit=True):
        instance = super().save(commit=False)
        if self.cleaned_data.get('use_petty_cash'):
            instance.petty_cash = get_petty_cash_pool_record()
        else:
            instance.petty_cash = None
        if commit:
            instance.save()
            self.save_m2m()
        return instance


