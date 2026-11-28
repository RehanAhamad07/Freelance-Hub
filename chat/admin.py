from django.contrib import admin
from .models import Conversation, Message, Report

@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ('id', 'participants_display', 'last_message_snippet', 'created_at', 'updated_at')

    def participants_display(self, obj):
        return ", ".join(u.username for u in obj.participants.all())

    def last_message_snippet(self, obj):
        return obj.last_message[:40] if obj.last_message else "-"

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('id', 'conversation', 'sender', 'text_preview', 'has_audio', 'has_image', 'flagged', 'created_at')
    search_fields = ('sender__username', 'text')
    list_filter = ('flagged', 'read', 'created_at')

    def text_preview(self, obj):
        return obj.text[:50] if obj.text else "(Attachment)"

    def has_audio(self, obj):
        return bool(obj.audio)
    has_audio.boolean = True

    def has_image(self, obj):
        return bool(obj.image)
    has_image.boolean = True

@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ('id', 'reported_by', 'reported_user', 'reason', 'status', 'created_at')
    list_filter = ('status', 'reason', 'created_at')
    search_fields = ('reported_by__username', 'reported_user__username', 'description')
