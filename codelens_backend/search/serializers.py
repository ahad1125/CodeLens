from rest_framework import serializers
from search.models import SearchQuery as SearchQueryLog
class SearchRequestSerializer(serializers.Serializer):
    query=serializers.CharField(max_length=500)
    repository_id=serializers.IntegerField()
    limit=serializers.IntegerField(default=10,required=False)
    
    
class SearchQueryLogSerializer(serializers.ModelSerializer):
    class Meta:
        model=SearchQueryLog
        fields=['id','repository','query_text','result_count','created_at']
        