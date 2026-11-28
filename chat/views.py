import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.db.models import Q

from .models import Conversation, Message, Report
from .moderation import moderate_message
from accounts.models import User


@login_required
def chat_inbox_view(request, conversation_id=None):
    user = request.user
    
    # All active conversations for this user
    conversations_qs = Conversation.objects.filter(
        participants=user
    ).exclude(deleted_by=user).prefetch_related('participants')
    
    conversations = []
    for c in conversations_qs:
        c.other = c.get_other_participant(user)
        conversations.append(c)

    active_chat = None
    messages_list = []
    other_user = None

    if conversation_id:
        active_chat = get_object_or_404(Conversation, id=conversation_id, participants=user)
    elif conversations:
        active_chat = conversations[0]

    if active_chat:
        other_user = active_chat.get_other_participant(user)
        messages_list = active_chat.messages.select_related('sender').all()
        # Mark incoming messages as read
        active_chat.messages.filter(read=False).exclude(sender=user).update(read=True)

    # Check if other_user is blocked
    is_blocked = False
    is_muted = False
    if other_user:
        is_blocked = user.blocked_users.filter(id=other_user.id).exists()
    if active_chat:
        is_muted = active_chat.muted_by.filter(id=user.id).exists()

    return render(request, 'chat/chat.html', {
        'conversations': conversations,
        'active_chat': active_chat,
        'other_user': other_user,
        'messages_list': messages_list,
        'is_blocked': is_blocked,
        'is_muted': is_muted,
    })


@login_required
@require_POST
def start_conversation_view(request):
    receiver_id = request.POST.get('receiver_id')
    if not receiver_id:
        messages.error(request, "Receiver not specified.")
        return redirect('chat:chat_inbox')

    try:
        receiver = get_object_or_404(User, id=int(receiver_id))
    except (ValueError, TypeError):
        messages.error(request, "Invalid receiver.")
        return redirect('chat:chat_inbox')

    if receiver.id == request.user.id:
        messages.error(request, "You cannot chat with yourself.")
        return redirect(request.META.get('HTTP_REFERER', '/'))

    # Find existing conversation
    conv = Conversation.objects.filter(participants=request.user).filter(participants=receiver).first()
    if not conv:
        conv = Conversation.objects.create()
        conv.participants.add(request.user, receiver)

    # Unhide if deleted previously
    conv.deleted_by.remove(request.user)
    return redirect('chat:chat_detail', conversation_id=conv.id)


@login_required
@require_POST
def send_message_api(request, conversation_id):
    conv = get_object_or_404(Conversation, id=conversation_id, participants=request.user)
    
    text = request.POST.get('text', '').strip()
    image = request.POST.get('image', '').strip()
    audio = request.POST.get('audio', '').strip()

    if not text and not image and not audio:
        return JsonResponse({'error': 'Message content cannot be empty'}, status=400)

    # Moderation
    mod_result = moderate_message(text) if text else {'flagged': False, 'reasons': []}

    msg = Message.objects.create(
        conversation=conv,
        sender=request.user,
        text=text,
        image=image,
        audio=audio,
        flagged=mod_result['flagged'],
        flag_reasons=mod_result['reasons']
    )

    preview = text or ('📷 Sent an image' if image else '🎤 Sent a voice message')
    conv.last_message = preview
    conv.last_message_at = timezone.now()
    conv.save()

    # If it was a normal form post redirect back to chat
    if request.headers.get('x-requested-with') != 'XMLHttpRequest' and request.GET.get('format') != 'json':
        if mod_result['flagged']:
            messages.warning(request, f"Notice: {mod_result['reasons'][0]}")
        return redirect('chat:chat_detail', conversation_id=conv.id)

    return JsonResponse({
        'id': msg.id,
        'sender_id': msg.sender_id,
        'sender_name': msg.sender.display_name,
        'text': msg.text,
        'image': msg.image,
        'audio': msg.audio,
        'flagged': msg.flagged,
        'flag_reasons': msg.flag_reasons,
        'created_at': msg.created_at.strftime('%I:%M %p')
    })


@login_required
def get_messages_api(request, conversation_id):
    conv = get_object_or_404(Conversation, id=conversation_id, participants=request.user)
    last_id = request.GET.get('last_id')
    
    msgs_qs = conv.messages.select_related('sender').all()
    if last_id and last_id.isdigit():
        msgs_qs = msgs_qs.filter(id__gt=int(last_id))

    data = []
    for m in msgs_qs:
        data.append({
            'id': m.id,
            'sender_id': m.sender_id,
            'sender_name': m.sender.display_name,
            'is_me': m.sender_id == request.user.id,
            'text': m.text,
            'image': m.image,
            'audio': m.audio,
            'flagged': m.flagged,
            'flag_reasons': m.flag_reasons,
            'created_at': m.created_at.strftime('%I:%M %p')
        })

    return JsonResponse({'messages': data})


@login_required
@require_POST
def block_user_view(request, user_id):
    target = get_object_or_404(User, id=user_id)
    request.user.blocked_users.add(target)
    messages.success(request, f"{target.display_name} has been blocked.")
    return redirect(request.META.get('HTTP_REFERER', '/chat/'))


@login_required
@require_POST
def unblock_user_view(request, user_id):
    target = get_object_or_404(User, id=user_id)
    request.user.blocked_users.remove(target)
    messages.success(request, f"{target.display_name} unblocked.")
    return redirect(request.META.get('HTTP_REFERER', '/chat/'))


@login_required
@require_POST
def toggle_mute_view(request, conversation_id):
    conv = get_object_or_404(Conversation, id=conversation_id, participants=request.user)
    if conv.muted_by.filter(id=request.user.id).exists():
        conv.muted_by.remove(request.user)
        messages.success(request, "Conversation unmuted.")
    else:
        conv.muted_by.add(request.user)
        messages.success(request, "Conversation muted.")
    return redirect('chat:chat_detail', conversation_id=conv.id)


@login_required
@require_POST
def clear_conversation_view(request, conversation_id):
    conv = get_object_or_404(Conversation, id=conversation_id, participants=request.user)
    conv.deleted_by.add(request.user)
    messages.success(request, "Chat conversation cleared.")
    return redirect('chat:chat_inbox')


@login_required
@require_POST
def report_user_view(request):
    reported_user_id = request.POST.get('reported_user_id')
    reason = request.POST.get('reason', 'other')
    description = request.POST.get('description', '').strip()
    conversation_id = request.POST.get('conversation_id')

    reported_user = get_object_or_404(User, id=reported_user_id)
    conv = None
    if conversation_id:
        conv = Conversation.objects.filter(id=conversation_id).first()

    Report.objects.create(
        reported_by=request.user,
        reported_user=reported_user,
        conversation=conv,
        reason=reason,
        description=description
    )

    messages.success(request, "Thank you. Your report has been submitted to moderators.")
    return redirect(request.META.get('HTTP_REFERER', '/chat/'))
