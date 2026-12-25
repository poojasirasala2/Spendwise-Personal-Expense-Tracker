import json
from django.shortcuts import render, redirect,get_object_or_404
from django.shortcuts import get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from .forms import TransactionForm
from .models import Transaction
from datetime import date
from .models import Transaction,Budget
from .forms import TransactionForm,BudgetForm
from django.contrib.auth import login,logout
from django.contrib.auth.forms import UserCreationForm


@login_required(login_url='/login/')
def dashboard(request):
    transactions=Transaction.objects.filter(
        user=request.user

    ).order_by('-date')

    total_income=transactions.filter(
        transaction_type='Income'
    ).aggregate(amount_sum=Sum('amount'))['amount_sum'] or 0

    total_expenses=transactions.filter(
            transaction_type='Expense'
        ).aggregate(amount_sum=Sum('amount'))['amount_sum'] or 0
    
    balance=total_income - total_expenses

    today = date.today()
    budget=Budget.objects.filter(
            user=request.user,
            month=today.month,
            year=today.year
        ).first()
    budget_amount=budget.amount if budget else 0
    
    
    
    context = {
        'transactions':transactions,
        'total_income':total_income,
        'total_expenses':total_expenses,
        'balance':balance,
        'budget_amount':budget_amount,
    }

    return render(request,'expenses/dashboard.html',context)
@login_required(login_url='/login/')
def add_transaction(request):

    if request.method == 'POST':
        form = TransactionForm(request.POST)

        if form.is_valid():
            Transaction = form.save(commit=False)
            Transaction.user = request.user
            Transaction.save()

            return redirect('dashboard')

    else:
        form = TransactionForm()

    return render(
        request,
        'expenses/transaction_form.html',
        {'form': form}
    )

@login_required(login_url='/login/')
def delete_transaction(request,id):
    transaction= get_object_or_404(
        Transaction,
        id=id,
        user=request.user
    )

    if request.method == 'POST':
        transaction.delete()
        return redirect('dashboard')

    return render(
        request,
        'expenses/delete_transaction.html',
        {'transaction':transaction}

    )

@login_required(login_url='/login/')
def edit_transaction(request,id):
    transaction= get_object_or_404(
            Transaction,
            id=id,
            user=request.user
        )
    form=TransactionForm(instance=transaction)
    if request.method == 'POST':
     form = TransactionForm(
        request.POST,
        instance=transaction
     )
    if form.is_valid():
        form.save()
        return redirect('dashboard')
    

    return render(
            request,'expenses/edit_transaction.html',{
            'form':form,
            'transaction':transaction
        }
    )

@login_required(login_url='/login/')
def income_management(request):
   incomes = Transaction.objects.filter(
     user=request.user,
     transaction_type='Income',
    ).order_by('-date')

   total_income = incomes.aggregate(
    total=Sum('amount')
    )['total'] or 0

   context = {
    'incomes':incomes,
    'total_income':total_income,
   }

   return render(
    request,
    'expenses/income_management.html',
    context
)

@login_required(login_url='/login/')
def expense_management(request):
   expenses = Transaction.objects.filter(
     user=request.user,
     transaction_type='Expense',
    ).order_by('-date')

   total_expenses= expenses.aggregate(
    total=Sum('amount')
    )['total'] or 0

   context = {
    'expenses':expenses,
    'total_expenses':total_expenses,
   }

   return render(
    request,
    'expenses/expense_management.html',
    context
)

@login_required(login_url='/login/')
def budget_management(request):   

    today = date.today()

    budget=Budget.objects.filter(
        user=request.user,
        month=today.month,
        year=today.year
    ).first()

    if request.method == 'POST':
        form = BudgetForm(request.POST,instance=budget)
        if form.is_valid():
            new_budget=form.save(commit=False)
            new_budget.user=request.user
            new_budget.month=today.month
            new_budget.year=today.year
            new_budget.save()

        return redirect('budget_management')
    else:
        form=BudgetForm(instance=budget)

    expenses = Transaction.objects.filter(
        user=request.user,
        transaction_type='Expense',
        date__month=today.month,
        date__year=today.year
    )

    total_expenses = expenses.aggregate(
    total=Sum('amount')
    )['total'] or 0
    
    budget_amount=budget.amount if budget else 0
    remaining_budget = budget_amount - total_expenses

    context = {
    'form':form,
    'budget_amount':budget_amount,
    'total_expenses':total_expenses,
    'remaining_budget':remaining_budget,

}
    
    return render(
        request,
        'expenses/budget_management.html',context
     )


@login_required(login_url='/admin/login/')
def reports(request):

    transactions = Transaction.objects.filter(
        user=request.user
    )

    # Total Income
    total_income = transactions.filter(
        transaction_type='Income'
    ).aggregate(
        total=Sum('amount')
    )['total'] or 0

    # Total Expenses
    total_expenses = transactions.filter(
        transaction_type='Expense'
    ).aggregate(
        total=Sum('amount')
    )['total'] or 0

    # Balance
    balance = total_income - total_expenses

    # Income and Expense widths
    max_amount = max(total_income, total_expenses, 1)

    income_width = (
        float(total_income) / float(max_amount)
    ) * 100

    expense_width = (
        float(total_expenses) / float(max_amount)
    ) * 100

    # Category-wise Expenses
    categories = transactions.filter(
        transaction_type='Expense'
    ).values('category').annotate(
        total=Sum('amount')
    ).order_by('-total')

    # Pie Chart Colors
    colors = [
        '#16a085',
        '#3498db',
        '#9b59b6',
        '#e67e22',
        '#e74c3c',
        '#f1c40f',
        '#34495e',
        '#1abc9c'
    ]

    category_data = []
    pie_segments = []
    start = 0

    for index, item in enumerate(categories):

        amount = float(item['total'])

        if float(total_expenses) > 0:
            percentage = (
                amount / float(total_expenses)
            ) * 100
        else:
            percentage = 0

        color = colors[index % len(colors)]

        end = start + percentage

        pie_segments.append(
            f"{color} {start}% {end}%"
        )

        category_data.append({
            'name': item['category'],
            'total': item['total'],
            'percentage': round(percentage, 1),
            'color': color,
            'width': percentage
        })

        start = end

    pie_gradient = ', '.join(pie_segments)

    if not pie_gradient:
        pie_gradient = '#e5e7eb 0% 100%'

    # Context
    context = {
        'total_income': total_income,
        'total_expenses': total_expenses,
        'balance': balance,
        'income_width': income_width,
        'expense_width': expense_width,
        'category_data': category_data,
        'pie_gradient': pie_gradient,
    }

    return render(
        request,
        'expenses/reports.html',
        context
    )

def register(request):
  if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user=form.save()
            login(request,user)
            return redirect('dashboard')
  else:
            form=UserCreationForm()
  return render(
            request,
            'expenses/register.html',
            {'form':form}
        )
def user_logout(request):
        logout(request)
        return redirect('login')

    