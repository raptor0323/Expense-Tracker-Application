import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'expence_manage_system.settings')
django.setup()

from django import forms
from expenses.models import Expense, PettyCash

class TestForm(forms.ModelForm):
    petty_cash = forms.ChoiceField(required=False)
    
    class Meta:
        model = Expense
        fields = ['petty_cash', 'amount']
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['petty_cash'].choices = [('', '---------'), ('Rahul', 'Rahul')]
        
    def clean_petty_cash(self):
        val = self.cleaned_data.get('petty_cash')
        if not val:
            return None
        pc = PettyCash.objects.filter(employee_name=val).first()
        return pc

data = {'amount': 100, 'petty_cash': 'Rahul'}
form = TestForm(data)
if form.is_valid():
    print("Valid!")
    exp = form.save(commit=False)
    print("Petty cash instance assigned:", exp.petty_cash)
else:
    print("Errors:", form.errors)
