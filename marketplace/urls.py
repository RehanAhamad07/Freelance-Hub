from django.urls import path
from . import views

app_name = 'marketplace'

urlpatterns = [
    path('', views.home_view, name='home'),
    path('services/', views.services_listing_view, name='services_listing'),
    path('service/<int:service_id>/', views.service_detail_view, name='service_detail'),
    path('service/<int:service_id>/delete/', views.delete_service_view, name='delete_service'),
    path('service/<int:service_id>/review/', views.create_review_view, name='create_review'),
    path('create-service/', views.create_service_view, name='create_service'),
    
    path('jobs/', views.jobs_listing_view, name='jobs_listing'),
    path('jobs/<int:job_id>/', views.job_detail_view, name='job_detail'),
    path('create-job/', views.create_job_view, name='create_job'),
    path('jobs/<int:job_id>/proposal/', views.submit_proposal_view, name='submit_proposal'),
    path('proposal/<int:proposal_id>/status/', views.update_proposal_status_view, name='update_proposal_status'),
    
    # Orders & Escrow
    path('order/create/<int:service_id>/', views.create_order_view, name='create_order'),
    path('orders/deliver/<int:order_id>/', views.deliver_order_view, name='deliver_order'),
    path('orders/accept/<int:order_id>/', views.accept_order_view, name='accept_order'),
    path('orders/revision/<int:order_id>/', views.revision_order_view, name='revision_order'),
    path('orders/dispute/<int:order_id>/', views.dispute_order_view, name='dispute_order'),
    path('orders/dispute/<int:order_id>/comment/', views.add_dispute_comment_view, name='add_dispute_comment'),
    path('orders/dispute/<int:order_id>/resolve/', views.admin_resolve_dispute_view, name='admin_resolve_dispute'),

    # AI Assistants
    path('ai/generate-description/', views.ai_generate_description_api, name='ai_generate_description'),
    path('ai/generate-proposal/', views.ai_generate_proposal_api, name='ai_generate_proposal'),

    # Notifications
    path('notifications/read/<int:notification_id>/', views.mark_notification_read_view, name='mark_notification_read'),
    path('notifications/read-all/', views.mark_all_notifications_read_view, name='mark_all_notifications_read'),
]
