
from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('add/',views.add_transaction,name='add_transaction'),
    path('delete/<int:id>/',views.delete_transaction,name='delete_transaction'),
    path('edit/<int:id>/',views.edit_transaction,name='edit_transaction'),
    path('income/',views.income_management,name='income_management'),
    path('expense/',views.expense_management,name='expense_management'),
    path('budget/',views.budget_management,name='budget_management'),
    path('reports/',views.reports,name='reports'),
    path('register/',views.register,name='register'),
    path('login/',auth_views.LoginView.as_view(template_name='expenses/login.html'),name='login'),
    path('logout/',views.user_logout,name='logout'),

]
