
import os
import django
from django.conf import settings
from django.template.loader import render_to_string
from django.shortcuts import render

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'expence_manage_system.settings')
django.setup()

from expenses.models import AccountTransfer, Account
from django.test import RequestFactory

def debug():
    try:
        from expenses.report_views import transfer_history_report
        factory = RequestFactory()
        request = factory.get('/reports/transfer-history/')
        response = render(request, 'expenses/reports/transfer_history_report.html', {'years': [], 'accounts': [], 'transfers': []})
        print("Response status:", response.status_code)
        if response.status_code != 200:
             print(response.content.decode())
    except Exception:
        import traceback
        import sys
        traceback.print_exc(file=sys.stdout)

if __name__ == "__main__":
    debug()
