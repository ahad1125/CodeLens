from rest_framework import serializers
from codeintel.models import CodeChunk,Symbol,SymbolReference

class CodeChunkSerializer(serializers.ModelSerializer):
    path=serializers.CharField(source='repo_file.path')
    
    class Meta:
        model=CodeChunk
        fields=['id','symbol_name','chunk_type','start_line','end_line','code','path']
        
        
class SymbolReferenceSerializer(serializers.ModelSerializer):
    path=serializers.CharField(source='repo_file.path')
    
    class Meta:
        model=SymbolReference
        fields=['path','line_number']
        
class SymbolSerializer(serializers.ModelSerializer):
    definition=CodeChunkSerializer(source='chunk')
    references=SymbolReferenceSerializer(many=True,read_only=True)
    
    class Meta:
        model=Symbol
        fields=['id','name','symbol_type','definition','references']