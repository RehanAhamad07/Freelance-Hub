from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('auth/google/callback/', views.google_oauth_callback, name='google_oauth_callback'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    path('forgot-password/', views.forgot_password_view, name='forgot_password'),
    path('reset-password/', views.reset_password_view, name='reset_password'),
    path('profile/', views.my_profile_view, name='my_profile'),
    path('profile/<int:user_id>/', views.profile_view, name='profile'),
    path('profile/update/', views.update_profile_view, name='update_profile'),
    path('profile/verification/', views.request_verification_view, name='request_verification'),
    path('profile/portfolio/add/', views.add_portfolio_item_view, name='add_portfolio_item'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('transactions/', views.transactions_view, name='transactions'),
    path('wallet/transaction/', views.wallet_transaction_view, name='wallet_transaction'),
    path('saved/', views.saved_items_view, name='saved_items'),
    path('save-service/<int:service_id>/', views.toggle_save_service_view, name='toggle_save_service'),
    path('save-job/<int:job_id>/', views.toggle_save_job_view, name='toggle_save_job'),
    path('change-currency/', views.change_currency_view, name='change_currency'),
    
    # Admin Portal
    path('admin-portal/', views.admin_dashboard_view, name='admin_dashboard'),
    path('admin-portal/ban/<int:user_id>/', views.admin_ban_user_view, name='admin_ban_user'),
    path('admin-portal/unban/<int:user_id>/', views.admin_unban_user_view, name='admin_unban_user'),
    path('admin-portal/verification/<int:user_id>/', views.admin_verification_view, name='admin_verification'),
    path('admin-portal/delete-service/<int:service_id>/', views.admin_delete_service_view, name='admin_delete_service'),
    path('admin-portal/delete-job/<int:job_id>/', views.admin_delete_job_view, name='admin_delete_job'),
]
