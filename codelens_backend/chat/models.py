from django.db import models

from repos.models import Repository
# Create your models here.

class ChatSession(models.Model):
    repository=models.ForeignKey(Repository,on_delete=models.CASCADE,related_name='chat_sessions')
    created_at=models.DateTimeField(auto_now_add=True)

class ChatMessage(models.Model):
    class Role(models.TextChoices):
        USER='user'
        ASSISTANT='assistant'
        
        
    session=models.ForeignKey(ChatSession,on_delete=models.CASCADE,related_name='messages')
    role=models.CharField(max_length=10,choices=Role.choices)
    content=models.TextField()
    
    citations=models.JSONField(default=list,blank=True)
    created_at=models.DateTimeField(auto_now_add=True)
    
    