from django.db import models

from repos.models import RepoFile

from django.contrib.postgres.search import SearchVectorField
from django.contrib.postgres.indexes import GinIndex

# Create your models here.


class CodeChunk(models.Model):
    
    class ChunkType(models.TextChoices):
        CLASS='class'
        FUNCTION='function'
        METHOD='method'
    
    repo_file=models.ForeignKey(RepoFile,on_delete=models.CASCADE,related_name='chunks')
    symbol_name=models.CharField(max_length=255)
    chunk_type=models.CharField(max_length=20,choices=ChunkType.choices)
    start_line=models.PositiveIntegerField()
    end_line=models.PositiveIntegerField()
    
    code=models.TextField()
    docstring=models.TextField(blank=True)
    imports=models.JSONField(blank=True,default=list)
    embedding_id=models.CharField(max_length=255,null=True,blank=True)
    search_vector=SearchVectorField(null=True)
    
    
    class Meta:
        indexes=[GinIndex(fields=['search_vector'])]
    
    def __str__(self):
        return f'{self.repo_file.path} - {self.symbol_name}'
    
class Symbol(models.Model):
    
    class SymbolType(models.TextChoices):
        CLASS='class'
        FUNCTION='function'
        METHOD='method'
        VARIABLE='variable'
    
    name=models.CharField(max_length=255)
    
    symbol_type=models.CharField(max_length=20,choices=SymbolType.choices,)
    
    chunk=models.OneToOneField(CodeChunk,on_delete=models.CASCADE,related_name='symbol')
    
    def __str__(self):
        return f'{self.name} - {self.symbol_type}'
    
    
class SymbolReference(models.Model):
    symbol=models.ForeignKey(Symbol,on_delete=models.CASCADE,related_name='references')
    repo_file=models.ForeignKey(RepoFile,on_delete=models.CASCADE,related_name='symbol_references')
    line_number=models.PositiveIntegerField()
    
    def __str__(self):
        return f'{self.symbol.name} - {self.repo_file.path}:{self.line_number}'
    


