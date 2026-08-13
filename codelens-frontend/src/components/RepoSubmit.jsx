import { useState } from "react";
import { createRepo } from "../api/client";

function RepoSubmit({ onRepoCreated }) {
  const [url, setUrl] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    try {
      const repo = await createRepo(url);
      setUrl("");
      onRepoCreated(repo);
    } catch (err) {
      setError("Could not add repository. Check the URL and try again.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <form
      onSubmit={handleSubmit}
      className="flex flex-col gap-2  p-4 border-b border-white/10"
    >
      <input
        type="text"
        value={url}
        onChange={(e) => setUrl(e.target.value)}
        placeholder="https://github.com/owner/repo"
        className="w-full  bg-black/30  text-sm font-mono text-white px-3 py-2 rounded-md border border-white/10 focus:border-accent focus:outline-none placeholder:text-muted"
        required
      />
      <button
        type="submit"
        disabled={loading}
        className="w-full  bg-accent font-sans text-bg font-semibold text-sm py-2 rounded-md hover:opacity-90 disabled:opacity-50 transition-opacity"
      >
        {loading ? "Adding..." : "+ Add repository"}
      </button>
      {error && <p className="text-pending text-xs">{error}</p>}
    </form>
  );
}

export default RepoSubmit;
