from django.test import TestCase
from .models import Expense, Account, TotalPayments


class ExpenseAccountFlowTests(TestCase):
	def setUp(self):
		# Ensure TotalPayments singleton exists with starting pool
		tp, _ = TotalPayments.objects.get_or_create(pk=1)
		tp.total_amount = 10000
		tp.revenue = 0
		tp.save()

		# Create or reset accounts
		office, _ = Account.objects.get_or_create(name='Office')
		mam, _ = Account.objects.get_or_create(name='Mam')
		office.balance = 0
		mam.balance = 0
		office.save()
		mam.save()

	def test_mam_expense_create_and_delete_restores_balance_and_pool(self):
		mam = Account.objects.get(name='Mam')
		tp = TotalPayments.objects.get(pk=1)

		# Set initial Mam balance to 2500 as in user's scenario
		mam.balance = 2500
		mam.save()

		# Create an expense of 2000 from Mam
		e = Expense.objects.create(account=mam, amount=2000)

		mam.refresh_from_db()
		tp.refresh_from_db()

		# After create, Mam should be reduced by 2000 and pool reduced by 2000
		self.assertEqual(mam.balance, 500)
		self.assertEqual(tp.total_amount, 8000)

		# Deleting expense should refund Mam and pool
		e.delete()
		mam.refresh_from_db()
		tp.refresh_from_db()

		self.assertEqual(mam.balance, 2500)
		self.assertEqual(tp.total_amount, 10000)

	def test_office_expense_create_and_delete_restores_balance_and_pool(self):
		office = Account.objects.get(name='Office')
		tp = TotalPayments.objects.get(pk=1)

		# Set initial Office balance to 3000
		office.balance = 3000
		office.save()

		# Create an expense of 1500 from Office
		e = Expense.objects.create(account=office, amount=1500)

		office.refresh_from_db()
		tp.refresh_from_db()

		# After create, Office should be reduced by 1500 and pool reduced by 1500
		self.assertEqual(office.balance, 1500)
		self.assertEqual(tp.total_amount, 8500)

		# Deleting expense should refund Office and pool
		e.delete()
		office.refresh_from_db()
		tp.refresh_from_db()

		self.assertEqual(office.balance, 3000)
		self.assertEqual(tp.total_amount, 10000)

