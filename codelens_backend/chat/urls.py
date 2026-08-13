from django.urls import path
from chat.views import ExplainView,ChatSessionListView


urlpatterns=[
    path('explain/',ExplainView.as_view(),name='explain'),
    path('chat-sessions/',ChatSessionListView.as_view(),name='chat-session-list'),
]