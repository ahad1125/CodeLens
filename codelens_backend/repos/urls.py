from django.urls import path
from repos.views import RepositoryCreateView,RepositoryListView,RepositoryDetailView

urlpatterns=[
    path('repos/',RepositoryCreateView.as_view(),name='repo-create'),
    path('repos/list/',RepositoryListView.as_view(),name='repo-list'),
    path('repos/<int:pk>/',RepositoryDetailView.as_view(),name='repo-detail'),
]