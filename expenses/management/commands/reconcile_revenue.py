from django.core.management.base import BaseCommand
from django.db.models import Sum
from expenses.models import Payment, TotalPayments

class Command(BaseCommand):
    help = 'Recalculate TotalPayments.revenue from Payment sum and set it (backup shown).'

    def handle(self, *args, **options):
        tp, _ = TotalPayments.objects.get_or_create(pk=1)
        old_rev = tp.revenue
        old_total = tp.total_amount
        
        self.stdout.write(self.style.WARNING(f'Syncing TotalPayments...'))
        tp.sync()
        
        self.stdout.write(self.style.SUCCESS(f'Done!'))
        self.stdout.write(f'Revenue: {old_rev} -> {tp.revenue}')
        self.stdout.write(f'Total Pool: {old_total} -> {tp.total_amount}')
