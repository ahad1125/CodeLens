from django.shortcuts import render

# Create your views here.

from django.utils import timezone

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.generics import ListAPIView,RetrieveAPIView
from rest_framework import status

from repos.models import Repository,IndexingJob
from repos.serializers import RepositoryCreateSerializer,RepositorySerializer
from repos.tasks import clone_and_walk_repo
from codeintel.tasks import parse_repo_chunks,index_repo_chunks,build_symbol_table,find_symbol_reference
from celery import chain


class RepositoryCreateView(APIView):
    def post(self,request):
        
        serializer=RepositoryCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        url=serializer.validated_data['url']
        name=url.rstrip('/').split('/')[-1]
        
        repo=Repository.objects.create(url=url,name=name)
        job=IndexingJob.objects.create(repository=repo,status=IndexingJob.Status.QUEUED)
        
        pipeline=chain(
            clone_and_walk_repo.s(repo.id),
            parse_repo_chunks.si(repo.id),
            build_symbol_table.si(repo.id),
            find_symbol_reference.si(repo.id),
            index_repo_chunks.si(repo.id,job.id),
        )
        
        result=pipeline.apply_async()
        
        job.task_id=result.id
        job.status=IndexingJob.Status.RUNNING
        job.started_at=timezone.now()
        job.save()
        
        return Response(
            RepositorySerializer(repo).data,status=status.HTTP_201_CREATED
        )
        


class RepositoryListView(ListAPIView):
    queryset=Repository.objects.all().order_by('-created_at')
    serializer_class=RepositorySerializer
    

class RepositoryDetailView(RetrieveAPIView):
    queryset=Repository.objects.all()
    serializer_class=RepositorySerializer