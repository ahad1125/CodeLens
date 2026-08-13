from django.shortcuts import render

# Create your views here.

from rest_framework.generics import ListAPIView,RetrieveAPIView
from rest_framework.filters import SearchFilter

from codeintel.models import CodeChunk,Symbol
from codeintel.serializers import CodeChunkSerializer,SymbolSerializer

class CodeChunkListView(ListAPIView):
    serializer_class=CodeChunkSerializer
    
    def get_queryset(self):
        repo_file_id=self.request.query_params.get('repo_file_id')
        repository_id=self.request.query_params.get('repository_id')
        qs=CodeChunk.objects.all().select_related('repo_file')
        
        if repo_file_id:
            qs=qs.filter(repo_file_id=repo_file_id)
        if repository_id:
            qs=qs.filter(repo_file__repository_id=repository_id)
        
        return qs
    
class SymbolDetailView(RetrieveAPIView):
    serializer_class=SymbolSerializer
    lookup_field='name'
    
    def get_queryset(self):
        repository_id=self.request.query_params.get('repository_id')
        qs=Symbol.objects.all().select_related('chunk__repo_file').prefetch_related('references__repo_file')
        if repository_id:
            qs=qs.filter(chunk__repo_file__repository_id=repository_id)
            
        return qs
    
    
class CodeChunkDetailView(RetrieveAPIView):
    queryset=CodeChunk.objects.all().select_related('repo_file')
    serializer_class=CodeChunkSerializer