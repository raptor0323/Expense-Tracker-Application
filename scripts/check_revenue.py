from django.db.models import Sum
from expenses.models import Payment, TotalPayments

def main():
    total_pay_sum = Payment.objects.aggregate(Sum('amount'))['amount__sum'] or 0
    tp = TotalPayments.objects.get_or_create(pk=1)[0]
    print('Sum of Payment.amount:', float(total_pay_sum))
    print('TotalPayments.revenue:', float(tp.revenue))
    print('Difference (payments - revenue):', float(total_pay_sum - (tp.revenue or 0)))
    print('\nLast 50 payments:')
    for p in Payment.objects.all().order_by('-created_at')[:50]:
        print(p.id, float(p.amount), p.created_at)

if __name__ == '__main__':
    main()
