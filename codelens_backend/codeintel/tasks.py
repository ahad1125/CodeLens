from celery import shared_task
from repos.models import RepoFile,Repository
from codeintel.models import CodeChunk
from codeintel.indexing import embed_and_store_chunks,update_search_vectors
from codeintel.models import Symbol

from tree_sitter import Language,Parser
import tree_sitter_python as tspython
import tree_sitter_javascript as tsjs
import tree_sitter_typescript as tsts

from django.utils import timezone
from repos.models import IndexingJob


import re
from repos.models import RepoFile
from codeintel.models import SymbolReference


PY_LANGUAGE=Language(tspython.language())
JS_LANGUAGE=Language(tsjs.language())
TS_LANGUAGE=Language(tsts.language_typescript())


PARSERS={
    'py':Parser(PY_LANGUAGE),
    'js':Parser(JS_LANGUAGE),
    'jsx':Parser(JS_LANGUAGE),
    'ts':Parser(TS_LANGUAGE),
    'tsx':Parser(TS_LANGUAGE),
}

NODE_TYPES={
    'py':{'function_definition':'function','class_definition':'class'},
    'js':{'function_declaration':'function','arrow_function':'function','class_declaration':'class'},
    'jsx':{'function_declaration':'function','arrow_function':'function','class_declaration':'class'},
    'ts':{'function_declaration':'function','arrow_function':'function','class_declaration':'class'},
    'tsx':{'function_declaration':'function','arrow_function':'function','class_declaration':'class'},
}

def get_name(node):
    name_node=node.child_by_field_name('name')
    if name_node:
        return name_node.text.decode()
    
    parent=node.parent
    
    if parent:
        if parent.type=='variable_declarator':
            id_node=parent.child_by_field_name('name')
            if id_node:
                return id_node.text.decode()
            
        if parent.type=='pair':
            key_node=parent.child_by_field_name('key')
            if key_node:
                return key_node.text.decode()
            
        if parent.type=='assignment_expression':
            left_node=parent.child_by_field_name('left')
            if left_node:
                return left_node.text.decode()
            
    return 'anonymous'
        
def get_docstring(node,language):
    if language!='py':
        return ''
    
    body=node.child_by_field_name('body')
    
    if not body or body.child_count==0:
        return ''
    
    first_statement=body.children[0]
    
    if first_statement.type=='expression_statement':
        expression=first_statement.children[0] if first_statement.children else None
        if expression and expression.type=='string':
            return expression.text.decode().strip('"\'')
    return ''

def extract_chunks(source_code:str,language:str):
    parser=PARSERS.get(language)
    node_type_map=NODE_TYPES.get(language)
    
    if not parser or not node_type_map:
        return []
    
    tree=parser.parse(bytes(source_code,'utf-8'))
    chunks=[]
    
    def walk(node):
        if node.type in node_type_map:
            
            chunks.append({
                'symbol_name':get_name(node),
                'chunk_type':node_type_map[node.type],
                'start_line':node.start_point[0]+1,
                'end_line':node.end_point[0]+1,
                'code':node.text.decode(),
                'docstring':get_docstring(node,language),
            })
        for child in node.children:
            walk(child)            
    walk(tree.root_node)
    return chunks

def extract_imports(source_code,language,parser):
    if language!='py':
        return []
    
    tree=parser.parse(bytes(source_code,'utf-8'))
    imports=[]
    
    for node in tree.root_node.children:
        if node.type in ('import_statement','import_from_statement'):
            imports.append(node.text.decode())
            
    return imports


@shared_task
def parse_repo_chunks(repo_id):
    files=RepoFile.objects.filter(repository_id=repo_id)
    total_chunks=0
    
    for repo_file in files:
    
        parser=PARSERS.get(repo_file.language)
        file_imports=extract_imports(repo_file.content,repo_file.language,parser) if parser else []
        chunks=extract_chunks(repo_file.content,repo_file.language)
        
    
        # chunks=extract_chunks(repo_file.content,repo_file.language)
        
        CodeChunk.objects.bulk_create([
            CodeChunk(
                repo_file=repo_file,
                symbol_name=chunk['symbol_name'],
                chunk_type=chunk['chunk_type'],
                start_line=chunk['start_line'],
                end_line=chunk['end_line'],
                code=chunk['code'],
                docstring=chunk['docstring'],
                imports=file_imports,
            )
            for chunk in chunks
        ])
        
        total_chunks+=len(chunks)
        
    return f'Created {total_chunks} chunks across {files.count()} files'


@shared_task
def index_repo_chunks(repo_id,job_id=None):
    chunks=CodeChunk.objects.filter(repo_file__repository_id=repo_id).select_related('repo_file')
    
    batch_size=50
    total=0
    
    for i in range(0,len(chunks),batch_size):
        batch=chunks[i:i+batch_size]
        embed_and_store_chunks(batch)
        total+=len(batch)
    
    update_search_vectors(repo_id)
    
    repo=Repository.objects.get(id=repo_id)
    repo.status=Repository.Status.DONE
    repo.last_indexed=timezone.now()
    repo.save()
    
    if job_id:
        job=IndexingJob.objects.get(id=job_id)
        job.status=IndexingJob.Status.SUCCESS
        job.finished_at=timezone.now()
        job.progress=100
        job.save()
    
    
        
    return f'Embedded and indexed {total} chunks (Chroma + FTS)'


@shared_task
def build_symbol_table(repo_id):
    chunks=CodeChunk.objects.filter(repo_file__repository_id=repo_id)
    
    symbols=[]
    
    for chunk in chunks:
        symbol_type=chunk.chunk_type if chunk.chunk_type in ('class','function') else 'method'
        symbols.append(Symbol(name=chunk.symbol_name,symbol_type=symbol_type,chunk=chunk))
        
    Symbol.objects.bulk_create(symbols,ignore_conflicts=True)
    return f'Created {len(symbols)} symbols'

@shared_task
def find_symbol_reference(repo_id):
    symbols=Symbol.objects.filter(chunk__repo_file__repository_id=repo_id)
    files=RepoFile.objects.filter(repository_id=repo_id)
    
    references=[]
    
    for symbol in symbols:
        pattern=re.compile(r'\b'+re.escape(symbol.name)+r'\b')
        for f in files:
            lines=f.content.split('\n')
            for i,line in enumerate(lines,start=1):
                
                if f.id==symbol.chunk.repo_file_id and i==symbol.chunk.start_line:
                    continue
                
                if pattern.search(line):
                    references.append(SymbolReference(symbol=symbol,repo_file=f,line_number=i))
    
    
    SymbolReference.objects.bulk_create(references,batch_size=500)
    
    return f'Created {len(references)} symbol references'