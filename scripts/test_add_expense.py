from django.test import Client
from django.urls import reverse
from django.conf import settings

c = Client()
if 'testserver' not in settings.ALLOWED_HOSTS:
    # allow the test client host so middleware doesn't reject it
    try:
        settings.ALLOWED_HOSTS.append('testserver')
    except Exception:
        settings.ALLOWED_HOSTS = list(settings.ALLOWED_HOSTS) + ['testserver']
url = reverse('add_expense')
# minimal valid data — all numeric fields present
post_data = {
    'rent': '0',
    'salary': '0',
    'utilities': '0',
    'tea': '0',
    'light_bill': '0',
    'travel': '0',
    'other': '0',
    'sponsorship': '0',
    'other_note': '',
    'college_name': '',
    'sponsorship_note': '',
}
resp = c.post(url, post_data)
print('status_code:', resp.status_code)
print('redirects to:', resp.url if resp.status_code in (301,302) else 'no redirect')
# If not redirected, print content snippet
if resp.status_code == 200:
    print(resp.content.decode('utf-8')[:1000])
