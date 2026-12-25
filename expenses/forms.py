from django import forms
from .models import Transaction,Budget

class TransactionForm(forms.ModelForm):

    class Meta:
        model = Transaction

        fields = [
            'title',
            'transaction_type',
            'category',
            'amount',
            'date',
            'description'
        ]

        Widgets = {
            'date': forms.DateInput(
                attrs={'type': 'date'}
            ),
        }
class BudgetForm(forms.ModelForm):

    class Meta:
        model = Budget
        fields=['amount']
