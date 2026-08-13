from django.shortcuts import render

# Create your views here.

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from rest_framework.generics import ListAPIView
from chat.serializers import ChatSessionSerializer

from search.hybrid import hybrid_search
from chat.llm_adapter import get_llm_adapter
from chat.models import ChatSession,ChatMessage
from codeintel.models import CodeChunk
from chat.serializers import ExplainRequestSerializer

class ExplainView(APIView):
    def post(self,request):
        serializer=ExplainRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        question=serializer.validated_data['question']
        repo_id=serializer.validated_data['repository_id']
        
        search_results=hybrid_search(question,repo_id,limit=5)
        
        chunk_ids=[r['chunk_id'] for r in search_results if r['chunk_id']]
        chunks=CodeChunk.objects.filter(id__in=chunk_ids).select_related('repo_file')
        
        
        chunks_by_id={
            chunk.id:chunk
            for chunk in chunks
        }
        
        
        
        context_chunks = []

        for result in search_results:
            chunk = chunks_by_id.get(result['chunk_id'])
        
            if not chunk:
                continue
            
            context_chunks.append({
                'chunk_id': chunk.id,
                'path': chunk.repo_file.path,
                'start_line': chunk.start_line,
                'end_line': chunk.end_line,
                'code': chunk.code,
                'symbol_name': chunk.symbol_name,
            })
        
        adapter=get_llm_adapter()
        answer=adapter.generate_explanation(question,context_chunks)
        
        session=ChatSession.objects.create(repository_id=repo_id)
        ChatMessage.objects.create(session=session,role='user',content=question)
        ChatMessage.objects.create(
            session=session,role='assistant',content=answer,
            citations=[{'chunk_id':c['chunk_id'],'path':c['path'],'start_line':c['start_line'],'end_line':c['end_line']} for c in context_chunks]
            
        )
        
        return Response({
            'answer':answer,
            'sources':context_chunks
        },status=status.HTTP_200_OK)
        
        
class ChatSessionListView(ListAPIView):
    serializer_class=ChatSessionSerializer
    
    def get_queryset(self):
        repo_id=self.request.query_params.get('repository_id')       
        qs=ChatSession.objects.all().order_by('-created_at')
        
        if repo_id:
            qs=qs.filter(repository_id=repo_id)
        
        return qs