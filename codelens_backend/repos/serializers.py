from rest_framework import serializers
from repos.models import Repository,RepoFile

class RepositorySerializer(serializers.ModelSerializer):
    class Meta:
        model=Repository
        fields=['id','url','name','status','last_indexed','created_at']
        read_only_fields=['id','status','last_indexed','created_at']
        
        
class RepositoryCreateSerializer(serializers.Serializer):
    url=serializers.URLField()