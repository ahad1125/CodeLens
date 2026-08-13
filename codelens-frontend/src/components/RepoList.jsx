import { useEffect, useState, useCallback } from "react";
import { listRepos, getRepo } from "../api/client";

const STATUS_COLORS = {
  pending: "text-pending",
  cloning: "text-pending",
  parsed: "text-pending",
  indexing: "text-pending",
  done: "text-success",
  failed: "text-red-500",
};

function RepoList({ activeRepoId, onSelectRepo, refreshKey }) {
  const [repos, setRepos] = useState([]);

  const fetchRepos = useCallback(() => {
    listRepos().then(setRepos).catch(console.error);
  }, []);

  useEffect(() => {
    fetchRepos();
  }, [fetchRepos, refreshKey]);

  // poll any repo that's not yet done/failed
  useEffect(() => {
    const inProgress = repos.filter(
      (r) => !["done", "failed"].includes(r.status),
    );
    if (inProgress.length === 0) return;

    const interval = setInterval(() => {
      Promise.all(inProgress.map((r) => getRepo(r.id))).then((updated) => {
        setRepos((prev) =>
          prev.map((r) => updated.find((u) => u.id === r.id) || r),
        );
      });
    }, 4000);

    return () => clearInterval(interval);
  }, [repos]);

  return (
    <div className="flex flex-col overflow-y-auto">
      {repos.map((repo) => (
        <button
          key={repo.id}
          onClick={() => onSelectRepo(repo.id)}
          className={`text-left px-4 py-3 border-b border-panel hover:bg-panel transition-colors ${
            activeRepoId === repo.id ? "bg-panel" : ""
          }`}
        >
          <div className="font-mono text-sm text-white truncate">
            {repo.name}
          </div>
          <div
            className={`text-xs mt-1 ${STATUS_COLORS[repo.status] || "text-muted"}`}
          >
            {repo.status}
          </div>
        </button>
      ))}
    </div>
  );
}

export default RepoList;
