from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from .models import Expense
from django.db.models import Sum
from datetime import datetime
from .forms import ExpenseForm

# Create your views here.
def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('dashboard')
    else:
        form = UserCreationForm()
    return render(request, 'expenses/register.html', {'form': form})

@login_required
def dashboard(request):
    now = datetime.now()
    expenses = Expense.objects.filter(user=request.user, date__month=now.month)
    total = expenses.aggregate(Sum('amount'))['amount__sum'] or 0

    category_data = {}
    for cat in Expense.CATEGORY_CHOICES:
        cat_total = expenses.filter(category=cat[0]).aggregate(Sum('amount'))['amount__sum'] or 0
        category_data[cat[0]] = cat_total

    return render(request, 'expenses/dashboard.html', {
        'expenses': expenses,
        'total': total,
        'category_data': category_data
    })

@login_required
def add_expense(request):
    if request.method == 'POST':
        form = ExpenseForm(request.POST)
        if form.is_valid():
            expense = form.save(commit=False)
            expense.user = request.user
            expense.save()
            return redirect('dashboard')
    else:
        form = ExpenseForm()
    return render(request, 'expenses/expense_form.html', {'form': form})


@login_required
def edit_expense(request, id):
    expense = get_object_or_404(Expense, id=id, user=request.user)
    if request.method == 'POST':
        form = ExpenseForm(request.POST, instance=expense)
        if form.is_valid():
            form.save()
            return redirect('dashboard')
    else:
        form = ExpenseForm(instance=expense)
    return render(request, 'expenses/expense_form.html', {'form': form})


@login_required
def delete_expense(request, id):
    expense = get_object_or_404(Expense, id=id, user=request.user)
    if request.method == 'POST':
        expense.delete()
        return redirect('dashboard')
    return render(request, 'expenses/confirm_delete.html', {'expense': expense})