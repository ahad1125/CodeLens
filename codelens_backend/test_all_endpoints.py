import requests

BASE = 'http://127.0.0.1:8000/api'


def check(label, resp, expected_status=200):
    ok = resp.status_code == expected_status
    print(f"{'PASS' if ok else 'FAIL'} | {label} | status={resp.status_code}")
    if not ok:
        print(f"   → {resp.text[:300]}")
    return resp.json() if ok else None


def run():
    # 1. Create a repo (full pipeline: clone -> parse -> symbols -> references -> index)
    resp = requests.post(f'{BASE}/repos/', json={'url': 'https://github.com/pallets/flask'})
    data = check('POST /repos/', resp, 201)
    repo_id = data['id']
    print(f"   repo_id={repo_id}")

    # 2. List repos
    resp = requests.get(f'{BASE}/repos/list/')
    check('GET /repos/list/', resp)

    # 3. Poll repo detail until done (max ~2 min)
    import time
    status = None
    for _ in range(24):
        resp = requests.get(f'{BASE}/repos/{repo_id}/')
        data = check('GET /repos/:id/', resp)
        status = data['status']
        if status == 'done':
            break
        time.sleep(10)
    print(f"   final status={status}")
    if status != 'done':
        print("   ABORTING remaining tests — pipeline did not finish")
        return

    # 4. Chunk list
    resp = requests.get(f'{BASE}/chunks/?repository_id={repo_id}')
    chunks = check('GET /chunks/?repository_id=', resp)
    print(f"   chunk count={len(chunks)}")

    # 5. Symbol detail (pick a real symbol name from the chunk list)
    sample_symbol = chunks[0]['symbol_name'] if chunks else None
    if sample_symbol:
        resp = requests.get(f'{BASE}/symbols/{sample_symbol}/?repository_id={repo_id}')
        check(f'GET /symbols/{sample_symbol}/', resp)

    # 6. Hybrid search
    resp = requests.post(f'{BASE}/search/', json={
        'query': 'user authentication',
        'repository_id': repo_id,
        'limit': 5
    })
    check('POST /search/', resp)

    # 7. Search query log
    resp = requests.get(f'{BASE}/search-queries/?repository_id={repo_id}')
    check('GET /search-queries/?repository_id=', resp)

    # 8. LLM Explain
    resp = requests.post(f'{BASE}/explain/', json={
        'question': 'How does the login flow work?',
        'repository_id': repo_id
    })
    check('POST /explain/', resp)

    # 9. Chat session history
    resp = requests.get(f'{BASE}/chat-sessions/?repository_id={repo_id}')
    check('GET /chat-sessions/?repository_id=', resp)

    print("\nAll endpoint checks completed.")


if __name__ == '__main__':
    run()