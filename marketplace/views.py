import json
from datetime import timedelta
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse, HttpResponseRedirect
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.db.models import Q

from .models import Service, ServiceAddon, Job, Proposal, Review, Order, Delivery, Notification
from .ai_utils import generate_job_description, generate_proposal_cover_letter
from accounts.models import User


def home_view(request):
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')
    return render(request, 'home.html')


def services_listing_view(request):
    services = Service.objects.select_related('freelancer').all()

    search = request.GET.get('search', '').strip()
    category = request.GET.get('category', '').strip()
    min_price = request.GET.get('minPrice', '').strip()
    max_price = request.GET.get('maxPrice', '').strip()
    min_rating = request.GET.get('minRating', '').strip()

    if search:
        services = services.filter(
            Q(title__icontains=search) | 
            Q(description__icontains=search) |
            Q(freelancer__name__icontains=search)
        )

    if category:
        services = services.filter(category=category)

    if min_price:
        try:
            services = services.filter(price__gte=float(min_price))
        except ValueError:
            pass

    if max_price:
        try:
            services = services.filter(price__lte=float(max_price))
        except ValueError:
            pass

    if min_rating:
        try:
            services = services.filter(rating__gte=float(min_rating))
        except ValueError:
            pass

    categories = [
        'Programming & Tech',
        'Graphics & Design',
        'Video & Animation',
        'Writing & Translation',
        'Music & Audio',
        'Other'
    ]

    return render(request, 'marketplace/services_listing.html', {
        'services': services,
        'categories': categories,
        'search': search,
        'selected_category': category,
        'min_price': min_price,
        'max_price': max_price,
        'min_rating': min_rating,
    })


def service_detail_view(request, service_id):
    service = get_object_or_404(Service.objects.select_related('freelancer'), id=service_id)
    reviews = service.reviews.select_related('client').all()
    addons = service.addons.all()
    
    is_owner = request.user.is_authenticated and (service.freelancer_id == request.user.id)

    return render(request, 'marketplace/service_detail.html', {
        'service': service,
        'reviews': reviews,
        'addons': addons,
        'is_owner': is_owner,
    })


@login_required
def create_service_view(request):
    if not request.user.is_freelancer:
        messages.error(request, "Only freelancers can publish services.")
        return redirect('marketplace:services_listing')

    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        description = request.POST.get('description', '').strip()
        category = request.POST.get('category', '').strip()
        price_str = request.POST.get('price', '').strip()
        delivery_time = request.POST.get('deliveryTime', '').strip()
        tags_str = request.POST.get('tags', '').strip()
        image_url = request.POST.get('image', '').strip()

        try:
            price = float(price_str)
        except (ValueError, TypeError):
            price = 50.0

        tags = [t.strip() for t in tags_str.split(',') if t.strip()]

        if not image_url:
            # High-resolution aesthetic category defaults
            default_images = {
                'Programming & Tech': 'https://images.unsplash.com/photo-1498050108023-c5249f4df085?auto=format&fit=crop&q=80&w=800',
                'Graphics & Design': 'https://images.unsplash.com/photo-1626785774573-4b799315345d?auto=format&fit=crop&q=80&w=800',
                'Video & Animation': 'https://images.unsplash.com/photo-1550745165-9bc0b252726f?auto=format&fit=crop&q=80&w=800',
                'Writing & Translation': 'https://images.unsplash.com/photo-1456513080510-7bf3a84b82f8?auto=format&fit=crop&q=80&w=800',
                'Music & Audio': 'https://images.unsplash.com/photo-1598488035139-bdbb2231ce04?auto=format&fit=crop&q=80&w=800',
            }
            image_url = default_images.get(category, 'https://images.unsplash.com/photo-1486312338219-ce68d2c6f44d?auto=format&fit=crop&q=80&w=800')

        service = Service.objects.create(
            title=title,
            description=description,
            category=category,
            price=price,
            delivery_time=delivery_time,
            tags=tags,
            image=image_url,
            freelancer=request.user
        )

        # Parse add-ons if supplied
        addon_titles = request.POST.getlist('addon_title[]')
        addon_prices = request.POST.getlist('addon_price[]')
        addon_descs = request.POST.getlist('addon_desc[]')

        for i in range(len(addon_titles)):
            if i < len(addon_prices) and addon_titles[i].strip():
                try:
                    p = float(addon_prices[i])
                    d = addon_descs[i] if i < len(addon_descs) else ''
                    ServiceAddon.objects.create(
                        service=service,
                        title=addon_titles[i].strip(),
                        price=p,
                        description=d.strip()
                    )
                except ValueError:
                    pass

        messages.success(request, "Your gig has been posted successfully!")
        return redirect('marketplace:service_detail', service_id=service.id)

    return render(request, 'marketplace/create_service.html')


@login_required
@require_POST
def delete_service_view(request, service_id):
    service = get_object_or_404(Service, id=service_id)
    if service.freelancer_id != request.user.id and not request.user.is_portal_admin:
        messages.error(request, "Unauthorized to delete this gig.")
        return redirect('marketplace:services_listing')

    service.delete()
    messages.success(request, "Gig deleted successfully.")
    return redirect('accounts:dashboard')


def jobs_listing_view(request):
    jobs = Job.objects.select_related('client').all()

    search = request.GET.get('search', '').strip()
    category = request.GET.get('category', '').strip()
    status = request.GET.get('status', 'open').strip()
    min_budget = request.GET.get('minBudget', '').strip()
    max_budget = request.GET.get('maxBudget', '').strip()

    if search:
        jobs = jobs.filter(
            Q(title__icontains=search) | 
            Q(description__icontains=search)
        )

    if category:
        jobs = jobs.filter(category=category)

    if status and status != 'all':
        jobs = jobs.filter(status=status)

    if min_budget:
        try:
            jobs = jobs.filter(budget__gte=float(min_budget))
        except ValueError:
            pass

    if max_budget:
        try:
            jobs = jobs.filter(budget__lte=float(max_budget))
        except ValueError:
            pass

    categories = [
        'Programming & Tech',
        'Graphics & Design',
        'Video & Animation',
        'Writing & Translation',
        'Music & Audio',
        'Other'
    ]

    return render(request, 'marketplace/jobs_listing.html', {
        'jobs': jobs,
        'categories': categories,
        'search': search,
        'selected_category': category,
        'status': status,
        'min_budget': min_budget,
        'max_budget': max_budget,
    })


def job_detail_view(request, job_id):
    job = get_object_or_404(Job.objects.select_related('client'), id=job_id)
    proposals = job.proposals.select_related('freelancer').all()
    
    is_client = request.user.is_authenticated and (job.client_id == request.user.id)
    user_proposal = None
    if request.user.is_authenticated:
        user_proposal = job.proposals.filter(freelancer=request.user).first()

    return render(request, 'marketplace/job_detail.html', {
        'job': job,
        'proposals': proposals,
        'is_client': is_client,
        'user_proposal': user_proposal,
    })


@login_required
def create_job_view(request):
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        description = request.POST.get('description', '').strip()
        category = request.POST.get('category', '').strip()
        budget_str = request.POST.get('budget', '').strip()
        delivery_time = request.POST.get('deliveryTime', '').strip()
        skills_str = request.POST.get('skills', '').strip()

        try:
            budget = float(budget_str)
        except (ValueError, TypeError):
            budget = 100.0

        skills = [s.strip() for s in skills_str.split(',') if s.strip()]

        job = Job.objects.create(
            title=title,
            description=description,
            category=category,
            budget=budget,
            delivery_time=delivery_time,
            skills=skills,
            client=request.user,
            status='open'
        )

        # Smart Matchmaking: notify freelancers with overlapping skills
        if skills:
            matching_freelancers = User.objects.filter(
                roles__contains='freelancer',
                is_banned=False
            ).exclude(id=request.user.id)[:20]

            for fl in matching_freelancers:
                user_skills = [str(s).lower() for s in (fl.skills or [])]
                overlap = any(req_s.lower() in user_skills for req_s in skills)
                if overlap:
                    Notification.objects.create(
                        recipient=fl,
                        type='job_match',
                        message=f'🎯 New job matching your skills: "{job.title}" — ${job.budget}',
                        link=f'/jobs/{job.id}/'
                    )

        messages.success(request, "Your job was posted and matching freelancers were notified!")
        return redirect('marketplace:job_detail', job_id=job.id)

    return render(request, 'marketplace/create_job.html')


@require_POST
def ai_generate_description_api(request):
    try:
        data = json.loads(request.body)
    except Exception:
        data = request.POST

    title = data.get('title', '')
    category = data.get('category', '')
    skills = data.get('skills', [])
    budget = data.get('budget')
    delivery_time = data.get('deliveryTime')

    desc = generate_job_description(title, category, skills, budget, delivery_time)
    return JsonResponse({'description': desc})


@login_required
@require_POST
def ai_generate_proposal_api(request):
    try:
        data = json.loads(request.body)
    except Exception:
        data = request.POST

    job_title = data.get('jobTitle', '')
    job_description = data.get('jobDescription', '')

    letter = generate_proposal_cover_letter(
        freelancer_name=request.user.display_name,
        freelancer_bio=request.user.bio,
        freelancer_skills=request.user.skills,
        job_title=job_title,
        job_description=job_description
    )
    return JsonResponse({'coverLetter': letter})


@login_required
@require_POST
def submit_proposal_view(request, job_id):
    job = get_object_or_404(Job, id=job_id)
    if job.client_id == request.user.id:
        messages.error(request, "You cannot bid on your own job.")
        return redirect('marketplace:job_detail', job_id=job.id)

    if Proposal.objects.filter(job=job, freelancer=request.user).exists():
        messages.error(request, "You have already submitted a proposal for this job.")
        return redirect('marketplace:job_detail', job_id=job.id)

    title = request.POST.get('title', '').strip() or f"Proposal for {job.title}"
    description = request.POST.get('description', '').strip()
    bid_amount_str = request.POST.get('bidAmount', '').strip()
    delivery_time = request.POST.get('deliveryTime', '').strip() or '7 Days'
    cover_letter = request.POST.get('coverLetter', '').strip()

    try:
        bid_amount = float(bid_amount_str)
    except (ValueError, TypeError):
        bid_amount = job.budget

    Proposal.objects.create(
        job=job,
        freelancer=request.user,
        title=title,
        description=description or cover_letter,
        bid_amount=bid_amount,
        delivery_time=delivery_time,
        cover_letter=cover_letter,
        status='pending'
    )

    Notification.objects.create(
        recipient=job.client,
        type='proposal_received',
        message=f'New proposal on your job "{job.title}" from {request.user.display_name}.',
        link=f'/jobs/{job.id}/'
    )

    messages.success(request, "Proposal submitted successfully!")
    return redirect('marketplace:job_detail', job_id=job.id)


@login_required
@require_POST
def update_proposal_status_view(request, proposal_id):
    proposal = get_object_or_404(Proposal.objects.select_related('job', 'freelancer'), id=proposal_id)
    new_status = request.POST.get('status')

    if new_status not in ['accepted', 'rejected', 'withdrawn']:
        messages.error(request, "Invalid proposal status.")
        return redirect('marketplace:job_detail', job_id=proposal.job.id)

    if new_status == 'withdrawn' and proposal.freelancer_id != request.user.id:
        messages.error(request, "Only the freelancer can withdraw the proposal.")
        return redirect('marketplace:job_detail', job_id=proposal.job.id)

    if new_status in ['accepted', 'rejected'] and proposal.job.client_id != request.user.id:
        messages.error(request, "Only the job owner can accept or reject proposals.")
        return redirect('marketplace:job_detail', job_id=proposal.job.id)

    proposal.status = new_status
    proposal.save()

    if new_status == 'accepted':
        Notification.objects.create(
            recipient=proposal.freelancer,
            type='proposal_accepted',
            message=f'Congratulations! Your proposal for "{proposal.job.title}" was accepted!',
            link=f'/jobs/{proposal.job.id}/'
        )
        messages.success(request, f"Accepted proposal from {proposal.freelancer.display_name}!")
    else:
        messages.info(request, f"Proposal marked as {new_status}.")

    return redirect('marketplace:job_detail', job_id=proposal.job.id)


# ─── Orders & Escrow Operations ───

@login_required
@require_POST
def create_order_view(request, service_id):
    service = get_object_or_404(Service.objects.select_related('freelancer'), id=service_id)
    if service.freelancer_id == request.user.id:
        messages.error(request, "You cannot purchase your own service.")
        return redirect('marketplace:service_detail', service_id=service.id)

    buyer = request.user
    addon_ids = request.POST.getlist('addons')
    selected_addons = []
    total_price = service.price

    if addon_ids:
        for aid in addon_ids:
            try:
                ad = service.addons.get(id=int(aid))
                total_price += ad.price
                selected_addons.append({'title': ad.title, 'price': ad.price})
            except Exception:
                pass

    # Wallet verification: convert order price to USD
    is_inr = service.currency == 'INR'
    price_in_usd = total_price / 80.0 if is_inr else total_price

    if buyer.wallet_balance < price_in_usd:
        messages.error(request, f"Insufficient wallet balance. Total required: ${price_in_usd:.2f}. Please deposit funds into your wallet.")
        return redirect('accounts:transactions')

    # Lock funds into escrow
    buyer.wallet_balance -= price_in_usd
    buyer.save()

    # Calculate deadline (e.g., '3 Days' -> 3 days from now)
    days = 3
    try:
        parts = service.delivery_time.split()
        if parts and parts[0].isdigit():
            days = int(parts[0])
    except Exception:
        pass
    deadline = timezone.now() + timedelta(days=days)

    order = Order.objects.create(
        client=buyer,
        freelancer=service.freelancer,
        service=service,
        price=total_price,
        currency=service.currency,
        escrow_amount=price_in_usd,
        selected_addons=selected_addons,
        status='in_progress',
        delivery_time=service.delivery_time,
        deadline=deadline
    )

    Notification.objects.create(
        recipient=service.freelancer,
        type='order_created',
        message=f'You have a new order for "{service.title}". Escrow funds (${price_in_usd:.2f}) secured.',
        link='/dashboard/'
    )

    messages.success(request, f"Order placed successfully! ${price_in_usd:.2f} is held safely in escrow.")
    return redirect('accounts:dashboard')


@login_required
@require_POST
def deliver_order_view(request, order_id):
    order = get_object_or_404(Order.objects.select_related('service', 'client'), id=order_id)
    if order.freelancer_id != request.user.id:
        messages.error(request, "Unauthorized to deliver for this order.")
        return redirect('accounts:dashboard')

    if order.status not in ['in_progress', 'disputed']:
        messages.error(request, "Order is not currently in progress.")
        return redirect('accounts:dashboard')

    message = request.POST.get('message', '').strip()
    file_url = request.POST.get('file_url', '').strip()
    
    # Handle uploaded file if provided
    if 'delivery_file' in request.FILES:
        uploaded_file = request.FILES['delivery_file']
        import os
        from django.conf import settings
        upload_path = os.path.join(settings.MEDIA_ROOT, 'deliveries', uploaded_file.name)
        with open(upload_path, 'wb+') as destination:
            for chunk in uploaded_file.chunks():
                destination.write(chunk)
        file_url = f"{settings.MEDIA_URL}deliveries/{uploaded_file.name}"

    if not file_url and not message:
        messages.error(request, "Please provide a delivery message or file link.")
        return redirect('accounts:dashboard')

    Delivery.objects.create(
        order=order,
        file=file_url,
        message=message
    )

    order.status = 'delivered'
    order.delivered_at = timezone.now()
    order.dispute_window_ends_at = timezone.now() + timedelta(hours=72)
    order.save()

    Notification.objects.create(
        recipient=order.client,
        type='work_delivered',
        message=f'Work has been delivered for "{order.service.title}". Please inspect and accept.',
        link='/dashboard/'
    )

    messages.success(request, "Work delivered to client! Escrow window active.")
    return redirect('accounts:dashboard')


@login_required
@require_POST
def accept_order_view(request, order_id):
    order = get_object_or_404(Order.objects.select_related('service', 'freelancer', 'client'), id=order_id)
    if order.client_id != request.user.id:
        messages.error(request, "Only the buyer can accept the delivery.")
        return redirect('accounts:dashboard')

    if order.status != 'delivered':
        messages.error(request, "Only delivered orders can be accepted.")
        return redirect('accounts:dashboard')

    seller = order.freelancer
    commission_rate = seller.freelancer_level_info['commission']
    platform_fee = round(order.escrow_amount * commission_rate, 2)
    payout_amount = round(order.escrow_amount - platform_fee, 2)

    seller.wallet_balance += payout_amount
    seller.total_earnings = (seller.total_earnings or 0.0) + payout_amount
    seller.completed_jobs = (seller.completed_jobs or 0) + 1
    seller.save()

    # Referral reward (2% of fee to referrer if applicable)
    buyer = order.client
    if buyer.referred_by and not order.referral_credited:
        referrer = buyer.referred_by
        bonus = round(platform_fee * 0.02, 2)
        if bonus > 0:
            referrer.wallet_balance += bonus
            referrer.save()
            order.referral_credited = True

    order.status = 'completed'
    order.escrow_amount = 0.0
    order.save()

    Notification.objects.create(
        recipient=seller,
        type='order_completed',
        message=f'Client accepted delivery for "{order.service.title}". ${payout_amount:.2f} credited to wallet ({round(commission_rate*100)}% fee applied).',
        link='/dashboard/'
    )

    messages.success(request, f"Order completed! ${payout_amount:.2f} released to freelancer.")
    return redirect('accounts:dashboard')


@login_required
@require_POST
def revision_order_view(request, order_id):
    order = get_object_or_404(Order.objects.select_related('service', 'freelancer'), id=order_id)
    if order.client_id != request.user.id:
        messages.error(request, "Unauthorized to request revision.")
        return redirect('accounts:dashboard')

    if order.status != 'delivered':
        messages.error(request, "Revision can only be requested on delivered orders.")
        return redirect('accounts:dashboard')

    order.status = 'in_progress'
    order.revision_count = (order.revision_count or 0) + 1
    order.save()

    Notification.objects.create(
        recipient=order.freelancer,
        type='revision_requested',
        message=f'Client requested a revision for "{order.service.title}". Order is back in progress.',
        link='/dashboard/'
    )

    messages.info(request, "Revision requested. The freelancer has been notified.")
    return redirect('accounts:dashboard')


@login_required
@require_POST
def dispute_order_view(request, order_id):
    order = get_object_or_404(Order.objects.select_related('service', 'client', 'freelancer'), id=order_id)
    is_client = order.client_id == request.user.id
    is_freelancer = order.freelancer_id == request.user.id

    if not is_client and not is_freelancer:
        messages.error(request, "Unauthorized.")
        return redirect('accounts:dashboard')

    if order.status != 'delivered':
        messages.error(request, "Only delivered orders can be disputed.")
        return redirect('accounts:dashboard')

    category = request.POST.get('category', 'quality_issue').strip()
    reason = request.POST.get('reason', '').strip()

    if len(reason) < 20:
        messages.error(request, "Please explain the dispute reason in at least 20 characters.")
        return redirect('accounts:dashboard')

    order.status = 'disputed'
    order.dispute_category = category
    order.dispute_reason = reason
    order.dispute_opened_by = request.user
    order.dispute_opened_at = timezone.now()

    timeline = list(order.dispute_timeline or [])
    timeline.append({
        'actor_id': request.user.id,
        'actor_name': request.user.display_name,
        'action': 'opened',
        'note': reason,
        'created_at': timezone.now().isoformat()
    })
    order.dispute_timeline = timeline
    order.save()

    recipient = order.freelancer if is_client else order.client
    Notification.objects.create(
        recipient=recipient,
        type='order_disputed',
        message=f'A dispute ({category.replace("_", " ")}) was opened for "{order.service.title}". Escrow is frozen pending review.',
        link='/dashboard/'
    )

    messages.warning(request, "Dispute submitted. Escrow is frozen pending resolution.")
    return redirect('accounts:dashboard')


@login_required
@require_POST
def add_dispute_comment_view(request, order_id):
    order = get_object_or_404(Order.objects.select_related('service', 'client', 'freelancer'), id=order_id)
    if order.client_id != request.user.id and order.freelancer_id != request.user.id:
        messages.error(request, "Unauthorized.")
        return redirect('accounts:dashboard')

    note = request.POST.get('note', '').strip()
    if len(note) < 5:
        messages.error(request, "Please enter a comment.")
        return redirect('accounts:dashboard')

    timeline = list(order.dispute_timeline or [])
    timeline.append({
        'actor_id': request.user.id,
        'actor_name': request.user.display_name,
        'action': 'comment',
        'note': note,
        'created_at': timezone.now().isoformat()
    })
    order.dispute_timeline = timeline
    order.save()

    messages.success(request, "Dispute evidence/comment recorded.")
    return redirect('accounts:dashboard')


@login_required
@require_POST
def admin_resolve_dispute_view(request, order_id):
    if not request.user.is_portal_admin:
        messages.error(request, "Admin access required.")
        return redirect('accounts:dashboard')

    order = get_object_or_404(Order.objects.select_related('service', 'client', 'freelancer'), id=order_id)
    outcome = request.POST.get('outcome')
    notes = request.POST.get('notes', 'Resolved by admin.').strip()

    if outcome not in ['released_to_seller', 'refunded_to_buyer']:
        messages.error(request, "Invalid resolution outcome.")
        return redirect('accounts:admin_dashboard')

    buyer = order.client
    seller = order.freelancer

    if outcome == 'released_to_seller':
        commission_rate = seller.freelancer_level_info['commission']
        fee = round(order.escrow_amount * commission_rate, 2)
        payout = round(order.escrow_amount - fee, 2)
        seller.wallet_balance += payout
        seller.total_earnings = (seller.total_earnings or 0.0) + payout
        seller.save()
        msg_text = f"Admin resolved dispute: funds released to freelancer (${payout:.2f})."
    else:
        buyer.wallet_balance += order.escrow_amount
        buyer.save()
        msg_text = f"Admin resolved dispute: full refund (${order.escrow_amount:.2f}) issued to buyer."

    order.status = 'completed'
    order.dispute_resolution = {
        'outcome': outcome,
        'notes': notes,
        'resolved_by': request.user.display_name,
        'resolved_at': timezone.now().isoformat()
    }
    timeline = list(order.dispute_timeline or [])
    timeline.append({
        'actor_id': request.user.id,
        'actor_name': f"Admin ({request.user.display_name})",
        'action': 'admin_resolution',
        'note': f"Outcome: {outcome}. {notes}",
        'created_at': timezone.now().isoformat()
    })
    order.dispute_timeline = timeline
    order.escrow_amount = 0.0
    order.save()

    Notification.objects.create(recipient=buyer, type='order_completed', message=msg_text, link='/dashboard/')
    Notification.objects.create(recipient=seller, type='order_completed', message=msg_text, link='/dashboard/')

    messages.success(request, f"Dispute on Order #{order.id} resolved ({outcome}).")
    return redirect('accounts:admin_dashboard')


@login_required
@require_POST
def create_review_view(request, service_id):
    service = get_object_or_404(Service, id=service_id)
    rating_str = request.POST.get('rating', '5')
    comment = request.POST.get('comment', '').strip()

    try:
        rating = int(rating_str)
        rating = max(1, min(5, rating))
    except ValueError:
        rating = 5

    if not comment:
        messages.error(request, "Please enter a comment for your review.")
        return redirect('marketplace:service_detail', service_id=service.id)

    Review.objects.create(
        service=service,
        client=request.user,
        client_name=request.user.display_name,
        rating=rating,
        comment=comment
    )

    messages.success(request, "Review posted successfully! Thank you for your feedback.")
    return redirect('marketplace:service_detail', service_id=service.id)


@login_required
@require_POST
def mark_notification_read_view(request, notification_id):
    notif = get_object_or_404(Notification, id=notification_id, recipient=request.user)
    notif.is_read = True
    notif.save()
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({'success': True})
    return redirect(request.META.get('HTTP_REFERER', '/'))


@login_required
@require_POST
def mark_all_notifications_read_view(request):
    Notification.objects.filter(recipient=request.user, is_read=False).update(is_read=True)
    next_url = request.POST.get('next') or request.META.get('HTTP_REFERER') or '/'
    return redirect(next_url)
