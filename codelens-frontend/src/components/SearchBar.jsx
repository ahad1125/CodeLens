import { useState } from "react";
import { search } from "../api/client";

function SearchBar({ repoId, onResults }) {
  const [query, setQuery] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!repoId || !query.trim()) return;
    setLoading(true);
    try {
      const data = await search(query, repoId, 10);
      onResults(data.results);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="flex gap-2 p-4">
      <input
        type="text"
        value={query}
        onChange={(e) => setQuery(e.target.value)}
        placeholder={repoId ? "Search this codebase..." : "Select a repo first"}
        disabled={!repoId}
        className="flex-1 bg-panel text-sm text-white px-3 py-2 rounded border border-panel focus:border-accent focus:outline-none disabled:opacity-50"
      />
      <button
        type="submit"
        disabled={!repoId || loading}
        className="bg-accent text-bg font-sans font-medium text-sm px-4 py-2 rounded hover:opacity-90 disabled:opacity-50"
      >
        {loading ? "Searching..." : "Search"}
      </button>
    </form>
  );
}

export default SearchBar;
