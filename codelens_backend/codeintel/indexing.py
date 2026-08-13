import chromadb
from sentence_transformers import SentenceTransformer
from codeintel.models import CodeChunk

from django.contrib.postgres.search import SearchVector

embedding_model=SentenceTransformer('all-MiniLM-L6-v2')
chroma_client=chromadb.PersistentClient(path='./chromadb_data')
collection=chroma_client.get_or_create_collection(name='code_chunks')


def embed_and_store_chunks(chunks):
    
    
    ids=[str(c.id) for c in chunks]
    documents=[c.code for c in chunks]
    metadatas=[
        {
            'repo_file_id':c.repo_file_id,
            'repository_id':c.repo_file.repository_id,
            'symbol_name':c.symbol_name,
            'chunk_type':c.chunk_type,
            'path':c.repo_file.path,
            'start_line':c.start_line,
            'end_line':c.end_line,
        }
        for c in chunks
    ]
    
    embeddings=embedding_model.encode(documents,show_progress_bar=False).tolist()
    
    collection.upsert(
        ids=ids,
        embeddings=embeddings,
        documents=documents,
        metadatas=metadatas,
    )
    
    for c in chunks:
        c.embedding_id=str(c.id)
    CodeChunk.objects.bulk_update(chunks,['embedding_id'])
    

def update_search_vectors(repo_id):
    chunks=CodeChunk.objects.filter(repo_file__repository_id=repo_id).update(
        search_vector=SearchVector('symbol_name',weight='A')+SearchVector('code',weight='B'))
    
    