from django.urls import path
from codeintel.views import CodeChunkListView,SymbolDetailView,CodeChunkDetailView

urlpatterns=[
    path('chunks/',CodeChunkListView.as_view(),name='chunk-list'),
    path('symbols/<str:name>/',SymbolDetailView.as_view(),name='symbol-detail'),
    path('chunks/<int:pk>/',CodeChunkDetailView.as_view(),name='chunk-detail'),
]