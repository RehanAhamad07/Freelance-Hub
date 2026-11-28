import json
import random
import urllib.request
from datetime import timedelta
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.hashers import make_password, check_password
from django.contrib import messages
from django.http import JsonResponse, HttpResponseRedirect
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings as django_settings

from django.db import models
from django.db.models import Q
from .models import User
from .forms import LoginForm, RegisterForm, ForgotPasswordForm, ResetPasswordForm
from marketplace.models import Service, Job, Order, SavedService, SavedJob, Notification


def login_view(request):
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')

    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            user = form.cleaned_data['user']
            login(request, user)
            messages.success(request, f"Welcome back, {user.display_name}!")
            next_url = request.GET.get('next') or 'accounts:dashboard'
            return redirect(next_url)
    else:
        form = LoginForm()

    return render(request, 'accounts/login.html', {'form': form})


@csrf_exempt
@require_POST
def google_oauth_callback(request):
    """
    Handle Google Sign-In callback.
    Receives the Google ID token (credential) from the frontend,
    verifies it with Google's tokeninfo endpoint, then logs in or
    creates the user.
    """
    credential = request.POST.get('credential', '')
    if not credential:
        messages.error(request, "Google authentication failed: No credential received.")
        return redirect('accounts:login')

    try:
        # Verify the ID token with Google's tokeninfo endpoint
        verify_url = f"https://oauth2.googleapis.com/tokeninfo?id_token={credential}"
        req = urllib.request.Request(verify_url)
        with urllib.request.urlopen(req, timeout=10) as response:
            token_data = json.loads(response.read().decode())

        # Validate the audience (client ID) matches ours
        expected_client_id = getattr(django_settings, 'GOOGLE_OAUTH_CLIENT_ID', '')
        if token_data.get('aud') != expected_client_id:
            messages.error(request, "Google authentication failed: Invalid token audience.")
            return redirect('accounts:login')

        email = token_data.get('email')
        name = token_data.get('name', '')
        picture = token_data.get('picture', '')

        if not email:
            messages.error(request, "Google authentication failed: No email in token.")
            return redirect('accounts:login')

        # Check if user already exists
        user = User.objects.filter(email=email).first()

        if user:
            # Existing user — check if banned
            if user.is_banned:
                messages.error(request, f"Your account has been banned: {user.banned_reason or 'Policy violation'}")
                return redirect('accounts:login')
            # Update profile picture from Google if user doesn't have one
            if not user.profile_picture and picture:
                user.profile_picture = picture
                user.save()
            login(request, user)
            messages.success(request, f"Welcome back, {user.display_name}! Signed in with Google.")
        else:
            # Create new user from Google profile
            username = email.split('@')[0]
            base_username = username
            counter = 1
            while User.objects.filter(username=username).exists():
                username = f"{base_username}{counter}"
                counter += 1

            user = User.objects.create_user(
                username=username,
                email=email,
                password=None,  # No password for OAuth users
                name=name,
                roles=['client', 'freelancer'],
                wallet_balance=5000.0,
                profile_picture=picture,
            )
            # Set unusable password so they can't login with password
            user.set_unusable_password()
            user.save()

            login(request, user)
            messages.success(request, f"Welcome to FreelanceHub, {user.display_name}! Account created with Google.")

        return redirect('accounts:dashboard')

    except urllib.error.URLError:
        messages.error(request, "Google authentication failed: Could not verify token. Please try again.")
        return redirect('accounts:login')
    except (json.JSONDecodeError, KeyError, ValueError) as e:
        messages.error(request, "Google authentication failed: Invalid token data.")
        return redirect('accounts:login')
    except Exception as e:
        messages.error(request, f"Google authentication failed: {str(e)}")
        return redirect('accounts:login')


def register_view(request):
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            name = form.cleaned_data['name']
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            ref_code = form.cleaned_data.get('referral_code')

            username = email.split('@')[0]
            base_username = username
            counter = 1
            while User.objects.filter(username=username).exists():
                username = f"{base_username}{counter}"
                counter += 1

            referred_by = None
            if ref_code:
                referred_by = User.objects.filter(referral_code=ref_code.strip()).first()

            user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                name=name,
                roles=['client', 'freelancer'],
                wallet_balance=5000.0,
                referred_by=referred_by
            )

            login(request, user)
            messages.success(request, f"Welcome to FreelanceHub, {user.display_name}!")
            return redirect('accounts:dashboard')
    else:
        initial = {}
        if 'ref' in request.GET:
            initial['referral_code'] = request.GET['ref']
        form = RegisterForm(initial=initial)

    return render(request, 'accounts/register.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('marketplace:home')


def forgot_password_view(request):
    if request.method == 'POST':
        form = ForgotPasswordForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            user = User.objects.filter(email=email).first()
            if user:
                otp = str(random.randint(100000, 999999))
                user.reset_password_otp = make_password(otp)
                user.reset_password_expires = timezone.now() + timedelta(minutes=15)
                user.save()
                
                # In development, flash the OTP in console and UI message for test convenience
                print(f"[AUTH] Password reset OTP for {email}: {otp}")
                messages.success(request, f"OTP has been generated! (Demo code: {otp})")
                return render(request, 'accounts/reset_password.html', {
                    'form': ResetPasswordForm(initial={'email': email}),
                    'email': email
                })
            else:
                messages.error(request, "No account registered with that email.")
    else:
        form = ForgotPasswordForm()

    return render(request, 'accounts/forgot_password.html', {'form': form})


def reset_password_view(request):
    if request.method == 'POST':
        form = ResetPasswordForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            otp = form.cleaned_data['otp'].strip()
            new_password = form.cleaned_data['new_password']

            user = User.objects.filter(email=email).first()
            if not user or not user.reset_password_otp or not user.reset_password_expires:
                messages.error(request, "Invalid or expired reset session.")
                return redirect('accounts:forgot_password')

            if timezone.now() > user.reset_password_expires:
                messages.error(request, "OTP has expired. Please request a new one.")
                return redirect('accounts:forgot_password')

            if not check_password(otp, user.reset_password_otp):
                messages.error(request, "Invalid OTP code.")
                return render(request, 'accounts/reset_password.html', {'form': form, 'email': email})

            user.set_password(new_password)
            user.reset_password_otp = None
            user.reset_password_expires = None
            user.save()

            messages.success(request, "Password has been reset successfully! You can now log in.")
            return redirect('accounts:login')
        else:
            email = request.POST.get('email', '')
            return render(request, 'accounts/reset_password.html', {'form': form, 'email': email})

    return redirect('accounts:forgot_password')


@login_required
def my_profile_view(request):
    return redirect('accounts:profile', user_id=request.user.id)


def profile_view(request, user_id):
    profile_user = get_object_or_404(User, id=user_id)
    user_services = Service.objects.filter(freelancer=profile_user)
    
    is_owner = request.user.is_authenticated and (request.user.id == profile_user.id)

    return render(request, 'accounts/profile.html', {
        'profile_user': profile_user,
        'user_services': user_services,
        'is_owner': is_owner,
    })


@login_required
@require_POST
def update_profile_view(request):
    user = request.user
    bio = request.POST.get('bio', '').strip()
    phone = request.POST.get('phone', '').strip()
    country = request.POST.get('country', '').strip()
    education_str = request.POST.get('education', '').strip()
    skills_str = request.POST.get('skills', '').strip()
    languages_str = request.POST.get('languages', '').strip()
    profile_picture = request.POST.get('profile_picture', '').strip()

    if bio:
        user.bio = bio
    if phone:
        user.phone = phone
    if country:
        user.country = country
    if profile_picture:
        user.profile_picture = profile_picture

    if skills_str:
        user.skills = [s.strip() for s in skills_str.split(',') if s.strip()]
    if education_str:
        user.education = [e.strip() for e in education_str.split(',') if e.strip()]
    if languages_str:
        user.languages = [l.strip() for l in languages_str.split(',') if l.strip()]

    user.save()
    messages.success(request, "Profile updated successfully!")
    return redirect('accounts:profile', user_id=user.id)


@login_required
@require_POST
def request_verification_view(request):
    document_url = request.POST.get('documentUrl', '').strip()
    if not document_url:
        messages.error(request, "Please provide a valid document or portfolio URL.")
        return redirect('accounts:profile', user_id=request.user.id)

    user = request.user
    user.verification_status = 'pending'
    user.verification_document = document_url
    user.save()

    messages.success(request, "Verification request submitted! Admin will review your credentials.")
    return redirect('accounts:profile', user_id=user.id)


@login_required
@require_POST
def add_portfolio_item_view(request):
    title = request.POST.get('title', '').strip()
    link = request.POST.get('link', '').strip()
    description = request.POST.get('description', '').strip()

    if not title or not link:
        messages.error(request, "Title and link are required.")
        return redirect('accounts:profile', user_id=request.user.id)

    user = request.user
    items = list(user.portfolio_items or [])
    items.append({
        'title': title,
        'link': link,
        'description': description
    })
    user.portfolio_items = items
    user.save()

    messages.success(request, "Portfolio item added successfully!")
    return redirect('accounts:profile', user_id=user.id)


@login_required
def dashboard_view(request):
    user = request.user
    
    # Orders where user is client or freelancer
    orders = Order.objects.filter(models.Q(client=user) | models.Q(freelancer=user)).select_related('client', 'freelancer', 'service')
    my_services = Service.objects.filter(freelancer=user)
    
    active_orders = orders.filter(status__in=['pending', 'in_progress', 'delivered', 'disputed'])
    completed_orders = orders.filter(status='completed')

    # Basic analytics
    earned = sum(o.price * 0.9 for o in completed_orders.filter(freelancer=user))
    spent = sum(o.price for o in orders.filter(client=user))

    return render(request, 'accounts/dashboard.html', {
        'orders': orders,
        'active_orders': active_orders,
        'completed_orders': completed_orders,
        'my_services': my_services,
        'earned': round(earned, 2),
        'spent': round(spent, 2),
    })


@login_required
def transactions_view(request):
    user = request.user
    orders = Order.objects.filter(models.Q(client=user) | models.Q(freelancer=user)).select_related('client', 'freelancer', 'service')
    
    total_earnings = sum(o.price * 0.9 for o in orders.filter(freelancer=user, status='completed'))
    total_spent = sum(o.price for o in orders.filter(client=user))

    return render(request, 'accounts/transactions.html', {
        'orders': orders,
        'total_earnings': round(total_earnings, 2),
        'total_spent': round(total_spent, 2),
    })


@login_required
@require_POST
def wallet_transaction_view(request):
    tx_type = request.POST.get('type')
    amount_str = request.POST.get('amount')

    try:
        val = float(amount_str)
        if val <= 0:
            raise ValueError()
    except (ValueError, TypeError):
        messages.error(request, "Please enter a valid amount greater than zero.")
        return redirect('accounts:transactions')

    user = request.user
    # Convert if session preferred currency is INR
    is_inr = request.session.get('preferred_currency') == 'INR'
    val_usd = val / 80.0 if is_inr else val

    if tx_type == 'withdraw':
        if user.wallet_balance < val_usd:
            messages.error(request, "Insufficient wallet balance.")
            return redirect('accounts:transactions')
        user.wallet_balance -= val_usd
        messages.success(request, f"Successfully withdrew {val:.2f} ({val_usd:.2f} USD equivalent).")
        Notification.objects.create(
            recipient=user,
            type='transaction_debit',
            message=f"Withdrew {val:.2f} from your wallet.",
            link='/transactions/'
        )
    elif tx_type == 'deposit':
        user.wallet_balance += val_usd
        messages.success(request, f"Successfully topped up wallet with {val:.2f} ({val_usd:.2f} USD equivalent).")
        Notification.objects.create(
            recipient=user,
            type='transaction_credit',
            message=f"Deposited {val:.2f} to your wallet.",
            link='/transactions/'
        )
    else:
        messages.error(request, "Invalid transaction type.")

    user.save()
    return redirect('accounts:transactions')


@login_required
def saved_items_view(request):
    user = request.user
    saved_services = SavedService.objects.filter(user=user).select_related('service', 'service__freelancer')
    saved_jobs = SavedJob.objects.filter(user=user).select_related('job', 'job__client')

    return render(request, 'accounts/saved_items.html', {
        'saved_services': saved_services,
        'saved_jobs': saved_jobs
    })


@login_required
@require_POST
def toggle_save_service_view(request, service_id):
    service = get_object_or_404(Service, id=service_id)
    saved = SavedService.objects.filter(user=request.user, service=service).first()
    if saved:
        saved.delete()
        is_saved = False
        msg = "Service removed from saved items"
    else:
        SavedService.objects.create(user=request.user, service=service)
        is_saved = True
        msg = "Service saved!"

    if request.headers.get('x-requested-with') == 'XMLHttpRequest' or request.GET.get('format') == 'json':
        return JsonResponse({'saved': is_saved, 'message': msg})
    
    messages.info(request, msg)
    return HttpResponseRedirect(request.META.get('HTTP_REFERER', '/services/'))


@login_required
@require_POST
def toggle_save_job_view(request, job_id):
    job = get_object_or_404(Job, id=job_id)
    saved = SavedJob.objects.filter(user=request.user, job=job).first()
    if saved:
        saved.delete()
        is_saved = False
        msg = "Job removed from saved items"
    else:
        SavedJob.objects.create(user=request.user, job=job)
        is_saved = True
        msg = "Job saved!"

    if request.headers.get('x-requested-with') == 'XMLHttpRequest' or request.GET.get('format') == 'json':
        return JsonResponse({'saved': is_saved, 'message': msg})

    messages.info(request, msg)
    return HttpResponseRedirect(request.META.get('HTTP_REFERER', '/jobs/'))


@require_POST
def change_currency_view(request):
    curr = request.POST.get('currency', 'USD')
    if curr in ['USD', 'INR']:
        request.session['preferred_currency'] = curr
    next_url = request.POST.get('next') or request.META.get('HTTP_REFERER') or '/'
    return redirect(next_url)


# ─── Admin Portal Views ───

@login_required
def admin_dashboard_view(request):
    if not request.user.is_portal_admin:
        messages.error(request, "Access restricted to administrators.")
        return redirect('accounts:dashboard')

    users = User.objects.all().order_by('-date_joined')
    disputes = Order.objects.filter(status='disputed').select_related('client', 'freelancer', 'service')
    services = Service.objects.all().select_related('freelancer').order_by('-created_at')
    jobs = Job.objects.all().select_related('client').order_by('-created_at')

    # Financial Analytics
    completed_orders = Order.objects.filter(status='completed')
    total_volume = sum(o.price for o in completed_orders)
    platform_revenue = round(total_volume * 0.10, 2)
    seller_payouts = round(total_volume - platform_revenue, 2)

    return render(request, 'admin_portal/admin_dashboard.html', {
        'users': users,
        'disputes': disputes,
        'services': services,
        'jobs': jobs,
        'total_volume': total_volume,
        'platform_revenue': platform_revenue,
        'seller_payouts': seller_payouts,
        'completed_orders_count': completed_orders.count()
    })


@login_required
@require_POST
def admin_ban_user_view(request, user_id):
    if not request.user.is_portal_admin:
        return JsonResponse({'error': 'Unauthorized'}, status=403)

    target_user = get_object_or_404(User, id=user_id)
    if target_user.is_portal_admin:
        messages.error(request, "Cannot ban an administrator.")
        return redirect('accounts:admin_dashboard')

    reason = request.POST.get('reason', 'Policy violation').strip()
    target_user.is_banned = True
    target_user.banned_reason = reason
    target_user.banned_at = timezone.now()
    target_user.save()

    messages.success(request, f"User {target_user.display_name} has been banned.")
    return redirect('accounts:admin_dashboard')


@login_required
@require_POST
def admin_unban_user_view(request, user_id):
    if not request.user.is_portal_admin:
        return JsonResponse({'error': 'Unauthorized'}, status=403)

    target_user = get_object_or_404(User, id=user_id)
    target_user.is_banned = False
    target_user.banned_reason = ''
    target_user.banned_at = None
    target_user.save()

    messages.success(request, f"User {target_user.display_name} unbanned.")
    return redirect('accounts:admin_dashboard')


@login_required
@require_POST
def admin_verification_view(request, user_id):
    if not request.user.is_portal_admin:
        return JsonResponse({'error': 'Unauthorized'}, status=403)

    target_user = get_object_or_404(User, id=user_id)
    new_status = request.POST.get('status')
    is_top_rated = request.POST.get('is_top_rated')

    if new_status in ['verified', 'rejected', 'pending', 'unverified']:
        target_user.verification_status = new_status
    if is_top_rated is not None:
        target_user.is_top_rated = (is_top_rated == 'true' or is_top_rated == '1' or is_top_rated is True)

    target_user.save()
    messages.success(request, f"Verification updated for {target_user.display_name}")
    return redirect('accounts:admin_dashboard')


@login_required
@require_POST
def admin_delete_service_view(request, service_id):
    if not request.user.is_portal_admin:
        return JsonResponse({'error': 'Unauthorized'}, status=403)

    service = get_object_or_404(Service, id=service_id)
    service.delete()
    messages.success(request, "Service removed by admin.")
    return redirect('accounts:admin_dashboard')


@login_required
@require_POST
def admin_delete_job_view(request, job_id):
    if not request.user.is_portal_admin:
        return JsonResponse({'error': 'Unauthorized'}, status=403)

    job = get_object_or_404(Job, id=job_id)
    job.delete()
    messages.success(request, "Job removed by admin.")
    return redirect('accounts:admin_dashboard')
