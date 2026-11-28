from django.urls import path
from . import views

app_name = 'chat'

urlpatterns = [
    path('', views.chat_inbox_view, name='chat_inbox'),
    path('<int:conversation_id>/', views.chat_inbox_view, name='chat_detail'),
    path('start/', views.start_conversation_view, name='start_conversation'),
    path('send/<int:conversation_id>/', views.send_message_api, name='send_message'),
    path('api/<int:conversation_id>/messages/', views.get_messages_api, name='get_messages'),
    path('block/<int:user_id>/', views.block_user_view, name='block_user'),
    path('unblock/<int:user_id>/', views.unblock_user_view, name='unblock_user'),
    path('mute/<int:conversation_id>/', views.toggle_mute_view, name='toggle_mute'),
    path('clear/<int:conversation_id>/', views.clear_conversation_view, name='clear_conversation'),
    path('report/', views.report_user_view, name='report_user'),
]
