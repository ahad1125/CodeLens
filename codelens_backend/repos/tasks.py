from celery import shared_task
import os
import shutil
import tempfile
import subprocess
import stat

from repos.models import Repository,RepoFile


EXT_WHITELIST={'.py','.js','.jsx','.ts','.tsx'}
IGNORE_DIRS={'.git','node_modules','venv','__pycache__','dist','build'}

def _remove_readonly(func,path,exc_info):
    os.chmod(path,stat.S_IWRITE)
    func(path)


@shared_task
def clone_and_walk_repo(repo_id):
    repo=Repository.objects.get(id=repo_id)
    repo.status=Repository.Status.CLONING
    repo.save()
    
    tmp_dir=os.path.join(tempfile.gettempdir(),'codelens',str(repo_id))
    if os.path.exists(tmp_dir):
        shutil.rmtree(tmp_dir,onerror=_remove_readonly)
        
    try:
        subprocess.run(
            ['git','clone','--depth','1',repo.url,tmp_dir],
            check=True,capture_output=True,text=True
        )
    except subprocess.CalledProcessError as e:
        repo.status=Repository.Status.FAILED
        repo.save()
        raise Exception(f'Clone failed: {e.stderr}')
    
    
    for root,dirs,files in os.walk(tmp_dir):
        dirs[:]=[d for d in dirs if d not in IGNORE_DIRS]
        for f in files:
            ext=os.path.splitext(f)[1]
            if ext in EXT_WHITELIST:
                full_path=os.path.join(root,f)
                rel_path=os.path.relpath(full_path,tmp_dir)
                
                try:
                    with open(full_path,'r',encoding='utf-8',errors='ignore') as file:
                        content=file.read()
                except Exception:
                    continue
                
                RepoFile.objects.create(
                    repository=repo,
                    path=rel_path,
                    language=ext.lstrip('.'),
                    size=os.path.getsize(full_path),
                    content=content
                )
                
    repo.status=Repository.Status.PARSED
    repo.save()
    
    
    shutil.rmtree(tmp_dir,onerror=_remove_readonly)
    
    return f'Indexed {RepoFile.objects.filter(repository=repo).count()} files'