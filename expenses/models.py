from django.db import models
from django.conf import settings
from django.contrib.auth.models import User

class Transaction(models.Model):

    TRANSACTION_TYPES = [
        ('Income', 'Income'),
        ('Expense', 'Expense'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    title = models.CharField(max_length=100)

    transaction_type = models.CharField(
        max_length=10,
        choices=TRANSACTION_TYPES
    )

    category = models.CharField(max_length=100)

    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    date = models.DateField()

    description = models.TextField(blank=True)

    def __str__(self):
        return self.title

class Budget(models.Model):
    user=models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )
    month = models.IntegerField()
    year = models.IntegerField()

    amount=models.DecimalField(
      max_digits=10,
      decimal_places=2
    )

    def __str__(self):
      return f"{self.user}-{self.month}/{self.year}"


