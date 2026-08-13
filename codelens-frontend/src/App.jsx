import { useState } from "react";
import RepoSubmit from "./components/RepoSubmit";
import RepoList from "./components/RepoList";
import SearchBar from "./components/SearchBar";
import SearchResults from "./components/SearchResults";
import ChatPanel from "./components/ChatPanel";
import CodeViewer from "./components/CodeViewer";

function App() {
  const [activeRepoId, setActiveRepoId] = useState(null);
  const [results, setResults] = useState([]);
  const [refreshKey, setRefreshKey] = useState(0);
  const [selectedResult, setSelectedResult] = useState(null);

  return (
    <div className="h-screen flex bg-bg text-white font-sans overflow-hidden">
      <aside className="w-80 flex-shrink-0 border-r border-white/10 flex flex-col overflow-hidden">
        <div className="px-4 py-5 border-b border-white/10">
          <h1 className="font-mono text-xl font-bold tracking-tight">
            CodeLens<span className="text-accent">.</span>
          </h1>
          <p className="text-xs text-muted mt-1">
            Codebase intelligence platform
          </p>
        </div>
        <RepoSubmit onRepoCreated={() => setRefreshKey((k) => k + 1)} />
        <RepoList
          activeRepoId={activeRepoId}
          onSelectRepo={setActiveRepoId}
          refreshKey={refreshKey}
        />
      </aside>

      <main className="flex-1 flex flex-col overflow-hidden">
        <div className="border-b border-white/10">
          <SearchBar repoId={activeRepoId} onResults={setResults} />
        </div>
        <div className="flex-1 overflow-y-auto py-4">
          <SearchResults results={results} onSelectResult={setSelectedResult} />
        </div>
      </main>

      <ChatPanel repoId={activeRepoId} onCitationClick={setSelectedResult} />

      {selectedResult && (
        <CodeViewer
          result={selectedResult}
          onClose={() => setSelectedResult(null)}
        />
      )}
    </div>
  );
}

export default App;
