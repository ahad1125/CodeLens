import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'codelens_backend.settings')
django.setup()

from repos.models import Repository, RepoFile
from repos.tasks import clone_and_walk_repo
from codeintel.tasks import parse_repo_chunks
from codeintel.models import CodeChunk


def run_test():
    repo = Repository.objects.create(
        url='https://github.com/tiangolo/full-stack-fastapi-template',
        name='fastapi-fullstack'
    )
    print(f"Created repo id={repo.id}")

    result1 = clone_and_walk_repo.delay(repo.id)
    print("Ingestion result:", result1.get(timeout=120))  # bigger repo, longer timeout

    repo.refresh_from_db()
    print("Repo status:", repo.status)

    file_count = RepoFile.objects.filter(repository=repo).count()
    languages = list(RepoFile.objects.filter(repository=repo).values_list('language', flat=True).distinct())
    print(f"Files ingested: {file_count}, languages: {languages}")

    # per-language breakdown
    from django.db.models import Count
    breakdown = RepoFile.objects.filter(repository=repo).values('language').annotate(count=Count('id'))
    print("Breakdown:", list(breakdown))

    result2 = parse_repo_chunks.delay(repo.id)
    print("Parsing result:", result2.get(timeout=120))

    chunk_count = CodeChunk.objects.filter(repo_file__repository=repo).count()
    print(f"Chunks created: {chunk_count}")

    # per-language chunk breakdown
    chunk_breakdown = CodeChunk.objects.filter(repo_file__repository=repo).values('repo_file__language').annotate(count=Count('id'))
    print("Chunk breakdown by language:", list(chunk_breakdown))

    print("\nSample chunks:")
    for c in CodeChunk.objects.filter(repo_file__repository=repo).order_by('?')[:10]:
        print(f"  [{c.repo_file.language}] {c.symbol_name} | {c.chunk_type} | lines {c.start_line}-{c.end_line}")

if __name__ == '__main__':
    run_test()