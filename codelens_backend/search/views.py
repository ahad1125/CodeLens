from django.shortcuts import render

# Create your views here.


from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from rest_framework.generics import ListAPIView


from search.serializers import SearchRequestSerializer,SearchQueryLogSerializer
from search.hybrid import hybrid_search
from search.models import SearchQuery as SearchQueryLog


class HybridSearchView(APIView):
    
    def post(self,request):
        serializer=SearchRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        query=serializer.validated_data['query']
        repo_id=serializer.validated_data['repository_id']
        limit=serializer.validated_data.get('limit',10)
        
        results=hybrid_search(query,repo_id,limit)
        
        SearchQueryLog.objects.create(
            repository_id=repo_id,
            query_text=query,
            result_count=len(results),
        )
        
        return Response({
            'results':results,
        },status=status.HTTP_200_OK)
        
        
        
class SearchQueryListView(ListAPIView):
    serializer_class=SearchQueryLogSerializer
    
    def get_queryset(self):
        repo_id=self.request.query_params.get('repository_id')
        qs=SearchQueryLog.objects.all().order_by('-created_at')
        
        if repo_id:
            qs=qs.filter(repository_id=repo_id)
        
        return qs