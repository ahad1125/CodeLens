from rest_framework import serializers
from chat.models import ChatMessage,ChatSession


class ExplainRequestSerializer(serializers.Serializer):
    question=serializers.CharField(max_length=1000)
    repository_id=serializers.IntegerField()
    
    
class ChatMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model=ChatMessage
        fields=['id','role','content','citations','created_at']
        
        
        
class ChatSessionSerializer(serializers.ModelSerializer):
    messages=ChatMessageSerializer(many=True,read_only=True)
    
    class Meta:
        model=ChatSession
        fields=['id','repository','created_at','messages']