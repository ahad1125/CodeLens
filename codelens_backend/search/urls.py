from django.urls import path
from search.views import HybridSearchView,SearchQueryListView

urlpatterns=[
    path('search/',HybridSearchView.as_view(),name='hybrid-search'),
    path('search-queries/',SearchQueryListView.as_view(),name='search-query-list'),
]