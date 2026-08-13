function SearchResults({ results, onSelectResult }) {
  if (!results || results.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center h-full text-center px-8">
        <p className="text-muted text-sm font-mono">// no results</p>
        <p className="text-muted text-xs mt-1">
          Pick a repo and search to see matches
        </p>
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-2 px-4">
      {results.map((r) => (
        <button
          key={r.chunk_id}
          onClick={() => onSelectResult(r)}
          className="text-left bg-panel/60 rounded-lg p-3 hover:bg-panel border border-white/5 hover:border-accent/50 transition-all"
        >
          <div className="flex items-center justify-between">
            <span className="font-mono text-sm text-white">
              {r.symbol_name}
            </span>
            <span className="text-[10px] text-muted uppercase tracking-wide bg-white/5 px-2 py-0.5 rounded">
              {r.source}
            </span>
          </div>
          <div className="font-mono text-xs text-accent mt-1.5">
            {r.path}:{r.start_line}
          </div>
        </button>
      ))}
    </div>
  );
}

export default SearchResults;
