from django.contrib import admin
from .models import (
    Service, ServiceAddon, Job, Proposal, Order,
    Delivery, Review, Notification,
    SavedService, SavedJob
)

@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ('title', 'freelancer', 'category', 'price', 'delivery_time', 'rating', 'created_at')
    search_fields = ('title', 'description', 'freelancer__username', 'freelancer__email')
    list_filter = ('category', 'created_at')

@admin.register(ServiceAddon)
class ServiceAddonAdmin(admin.ModelAdmin):
    list_display = ('title', 'service', 'price')

@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ('title', 'client', 'category', 'budget', 'status', 'created_at')
    search_fields = ('title', 'description', 'client__username', 'client__email')
    list_filter = ('status', 'category', 'created_at')

@admin.register(Proposal)
class ProposalAdmin(admin.ModelAdmin):
    list_display = ('job', 'freelancer', 'bid_amount', 'delivery_time', 'status', 'created_at')
    search_fields = ('job__title', 'freelancer__username', 'cover_letter')
    list_filter = ('status', 'created_at')

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'client', 'freelancer', 'price', 'escrow_amount', 'status', 'created_at')
    search_fields = ('client__username', 'freelancer__username', 'service__title')
    list_filter = ('status', 'created_at')

@admin.register(Delivery)
class DeliveryAdmin(admin.ModelAdmin):
    list_display = ('order', 'created_at')

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('service', 'client', 'rating', 'created_at')
    list_filter = ('rating', 'created_at')

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('recipient', 'type', 'message_snippet', 'is_read', 'created_at')
    list_filter = ('is_read', 'type', 'created_at')

    def message_snippet(self, obj):
        return obj.message[:40]

@admin.register(SavedService)
class SavedServiceAdmin(admin.ModelAdmin):
    list_display = ('user', 'service', 'created_at')

@admin.register(SavedJob)
class SavedJobAdmin(admin.ModelAdmin):
    list_display = ('user', 'job', 'created_at')
