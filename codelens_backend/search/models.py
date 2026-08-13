from django.db import models

from repos.models import Repository


# Create your models here.


class SearchQuery(models.Model):
    repository=models.ForeignKey(Repository,on_delete=models.CASCADE,related_name='search_queries')
    query_text=models.CharField(max_length=500)
    result_count=models.PositiveIntegerField(default=0)
    created_at=models.DateTimeField(auto_now_add=True)
    
    