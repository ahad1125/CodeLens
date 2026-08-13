from django.contrib.postgres.search import SearchQuery,SearchRank
from codeintel.models import CodeChunk
from codeintel.indexing import collection

def keyword_search(query_text,repo_id,limit=10):
    query=SearchQuery(query_text)
    results=CodeChunk.objects.filter(
        repo_file__repository_id=repo_id,
        search_vector=query
    ).annotate(
        rank=SearchRank('search_vector',query)
    ).order_by('-rank')[:limit]
    
    
    return [
        {
            'chunk_id':r.id,
            'symbol_name':r.symbol_name,
            'path':r.repo_file.path,
            'start_line':r.start_line,
            'end_line':r.end_line,
            'score':float(r.rank),
            'source':'keyword',
        }
        for r in results
    ]


def semantic_search(query_text,repo_id,limit=10):
    results=collection.query(
        query_texts=[query_text],
        n_results=limit,
        where={'repository_id':repo_id},
    )
    
    output=[]
    
    for chunk_id,meta,distance in zip(results['ids'][0],results['metadatas'][0],results['distances'][0]):
        
        output.append({
            'chunk_id':int(chunk_id),
            'symbol_name':meta['symbol_name'],
            'path':meta['path'],
            'start_line':meta['start_line'],
            'end_line':meta['end_line'],
            'score':1-distance,
            'source':'semantic',
        })
    return output
    
    
def normalize(results):
    if not results:
        return results
    
    scores=[r['score'] for r in results]
    min_s,max_s=min(scores),max(scores)
    range_s=max_s-min_s if max_s !=min_s else 1
    for r in results:
        r['score']=(r['score']-min_s)/range_s
        
    return results


    
def hybrid_search(query_text,repo_id,limit=10):
    keyword_results=normalize(keyword_search(query_text,repo_id,limit))
    semantic_results=normalize(semantic_search(query_text,repo_id,limit))
    
    merged={}
    
    for r in keyword_results+semantic_results:
        cid=r['chunk_id']
        if cid not in merged:
            merged[cid]=r
            merged[cid]['combined_score']=0
            
        weight=0.5
        
        merged[cid]['combined_score']+=r['score']*weight
        
    ranked=sorted(merged.values(),key=lambda x : x['combined_score'],reverse=True)
    
    return ranked[:limit]
        