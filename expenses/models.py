from django.db import models
from django.core.validators import MinValueValidator
from django.core.exceptions import ValidationError
from django.utils import timezone
class ExpenseCategory(models.Model):
	"""Category for expenses"""
	name = models.CharField(max_length=100, unique=True)
	description = models.TextField(blank=True, null=True)
	created_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		verbose_name_plural = "Expense Categories"
		ordering = ['name']

	def __str__(self):
		return self.name

class Expense(models.Model):
	# New fields for the redesigned Add Expense feature
	account = models.ForeignKey('Account', on_delete=models.SET_NULL, null=True, blank=True, related_name='expenses')
	category = models.ForeignKey('ExpenseCategory', on_delete=models.SET_NULL, null=True, blank=True, related_name='expenses')
	amount = models.DecimalField(max_digits=15, decimal_places=2, default=0, validators=[MinValueValidator(0)], blank=True, null=True)
	petty_cash = models.ForeignKey('PettyCash', on_delete=models.SET_NULL, null=True, blank=True, related_name='expenses')
	description = models.TextField(blank=True, null=True)
	
	# Original fields (kept for backward compatibility)
	rent = models.DecimalField(max_digits=10, decimal_places=2, default=0)
	salary = models.DecimalField(max_digits=10, decimal_places=2, default=0)
	utilities = models.DecimalField(max_digits=10, decimal_places=2, default=0)
	tea = models.DecimalField(max_digits=10, decimal_places=2, default=0)
	light_bill = models.DecimalField(max_digits=10, decimal_places=2, default=0)
	travel = models.DecimalField(max_digits=10, decimal_places=2, default=0)
	other = models.DecimalField(max_digits=10, decimal_places=2, default=0)
	sponsorship = models.DecimalField(max_digits=10, decimal_places=2, default=0)
	other_note = models.CharField(max_length=255, blank=True, default='')
	college_name = models.CharField(max_length=255, blank=True, default='')
	sponsorship_note = models.CharField(max_length=255, blank=True, default='')
	created_at = models.DateTimeField(default=timezone.now)

	def total(self):
		"""Return the meaningful total for this expense.

		If the new-style `amount` field is set (used by the simplified form), prefer that.
		Otherwise sum the legacy numeric fields so old-style records still work.
		"""
		# Prefer explicit amount when present
		if self.amount:
			return self.amount

		# Fallback to summing legacy fields
		return (
			(self.rent or 0) + (self.salary or 0) + (self.utilities or 0) + (self.tea or 0) +
			(self.light_bill or 0) + (self.travel or 0) + (self.other or 0) + (self.sponsorship or 0)
		)

	def __str__(self):
		if self.category and self.account:
			return f"Expense {self.id} - {self.category.name} - ₹{self.amount} - {self.created_at.strftime('%Y-%m-%d')}"
		return f"Expense {self.id} - {self.created_at.strftime('%Y-%m-%d')}"

class Payment(models.Model):
	PAYMENT_MODE_CHOICES = [
		('Cash', 'Cash'),
		('Bank Transfer', 'Bank Transfer'),
		('UPI', 'UPI'),
		('Card', 'Card'),
		('Other', 'Other'),
	]
	
	name = models.CharField(max_length=150)
	for_what = models.CharField(max_length=200, help_text="Purpose of payment")
	amount = models.DecimalField(
		max_digits=10, 
		decimal_places=2,
		validators=[MinValueValidator(0)]
	)
	payment_mode = models.CharField(
		max_length=20,
		choices=PAYMENT_MODE_CHOICES,
		default='Other'
	)
	note = models.TextField(blank=True, null=True)
	created_at = models.DateTimeField(default=timezone.now)

class PettyCash(models.Model):
	account = models.ForeignKey('Account', on_delete=models.SET_NULL, null=True, blank=True, related_name='petty_cash_issued')
	employee_name = models.CharField(max_length=100)
	amount_given = models.DecimalField(max_digits=10, decimal_places=2)
	purpose = models.CharField(max_length=255)
	date_given = models.DateField(default=timezone.now)
	amount_spent = models.DecimalField(max_digits=10, decimal_places=2, default=0)
	notes = models.TextField(blank=True, null=True)

	@property
	def balance(self):
		return self.amount_given - self.amount_spent

	def __str__(self):
		return self.employee_name



class TotalPayments(models.Model):
	"""
	Tracks the total pool of money.
	- Increases when Payments are added (revenue)
	- Decreases when Expenses are created
	- Decreases when money is transferred to accounts
	"""
	total_amount = models.DecimalField(max_digits=15, decimal_places=2, default=0, help_text="Current total pool amount")
	revenue = models.DecimalField(max_digits=15, decimal_places=2, default=0, help_text="Total revenue from payments (not affected by transfers)")
	notes = models.TextField(blank=True, null=True)
	updated_at = models.DateTimeField(auto_now=True)

	class Meta:
		verbose_name = "Total Payments"
		verbose_name_plural = "Total Payments"

	def __str__(self):
		return f"Total Payments Pool: ₹{self.total_amount} | Revenue: ₹{self.revenue}"

	def sync(self):
		"""Recalculate total_amount and revenue accurately from related models."""
		from django.db.models import Sum
		from .models import Payment, AccountTransfer
		
		# Revenue is simply the sum of all payments
		total_payments = Payment.objects.aggregate(t=Sum('amount'))['t'] or 0
		
		# Transfers out of the pool
		total_transfers = AccountTransfer.objects.aggregate(t=Sum('amount'))['t'] or 0
		
		self.revenue = total_payments
		self.total_amount = total_payments - total_transfers
		self.save()


class Account(models.Model):
	"""
	Represents an account (e.g., Office, Mam) that can receive transfers from TotalPayments.
	Tracks the balance in each account.
	"""
	ACCOUNT_TYPES = [
		('Office', 'Office'),
		('Mam', 'Mam'),
	]
	
	name = models.CharField(
		max_length=100,
		choices=ACCOUNT_TYPES,
		unique=True
	)
	balance = models.DecimalField(max_digits=15, decimal_places=2, default=0, help_text="Current balance in this account")
	notes = models.TextField(blank=True, null=True)
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	class Meta:
		ordering = ['name']

	def __str__(self):
		return f"{self.name} Account - Balance: ₹{self.balance}"


class AccountTransfer(models.Model):
	"""
	Records a transfer from TotalPayments to an Account.
	When created, it deducts from TotalPayments.available_amount and adds to Account.balance.
	"""
	account = models.ForeignKey(Account, on_delete=models.PROTECT, related_name='transfers')
	amount = models.DecimalField(
		max_digits=15,
		decimal_places=2,
		validators=[MinValueValidator(0)]
	)
	description = models.CharField(max_length=255, blank=True, default='')
	created_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		ordering = ['-created_at']

	def __str__(self):
		return f"Transfer ₹{self.amount} to {self.account.name} on {self.created_at.strftime('%Y-%m-%d')}"

	def clean(self):
		"""Ensure there are sufficient funds in TotalPayments to perform this transfer."""
		# get current total payments amount
		tp = TotalPayments.objects.get_or_create(pk=1)[0]
		available = tp.total_amount or 0
		if self.amount is None:
			raise ValidationError({'amount': 'Amount is required.'})
		if self.amount > available:
			raise ValidationError({'amount': 'Insufficient funds in Total Payments pool to transfer this amount.'})

	def save(self, *args, **kwargs):
		# Run full clean so model-level validation is enforced when saving programmatically
		self.full_clean()
		super().save(*args, **kwargs)

