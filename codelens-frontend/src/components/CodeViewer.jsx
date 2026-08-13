import React, { useEffect, useState } from "react";
import { Prism as SyntaxHighlighter } from "react-syntax-highlighter";
import { vscDarkPlus } from "react-syntax-highlighter/dist/esm/styles/prism";
import { getChunk } from "../api/client";

const LANG_MAP = {
  py: "python",
  js: "javascript",
  jsx: "jsx",
  ts: "typescript",
  tsx: "tsx",
};

function CodeViewer({ result, onClose }) {
  const [chunk, setChunk] = useState(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (!result) return null;

    setLoading(true);
    getChunk(result.chunk_id)
      .then(setChunk)
      .finally(() => setLoading(false));
  }, [result]);

  const ext = result.path?.split(".").pop()?.toLowerCase();
  const language = LANG_MAP[ext] || "text";

  return (
    <div className="fixed inset-y-0 right-0 w-1/2 bg-panel border-l border-white/10 flex flex-col shadow-2xl z-50">
      <div className="flex items-center justify-between px-4 py-3 border-b border-white/10">
        <div>
          <div className="font-mono text-xs text-white">
            {result.symbol_name}
          </div>

          <div className="font-mono text-xs text-accent mt-0.5">
            {result.path}:{result.start_line}
          </div>
        </div>

        <button
          onClick={onClose}
          className="text-muted hover:text-white text-sm px-2 py-1 rounded hover:bg-white/5"
        >
          ✕
        </button>
      </div>

      <div className="flex-1 overflow-y-auto">
        {loading && <p className="text-muted text-sm p-4">Loading</p>}
        {chunk && (
          <SyntaxHighlighter
            language={language}
            style={vscDarkPlus}
            showLineNumbers
            startingLineNumber={result.start_line}
            customStyle={{
              margin: 0,
              background: "transparent",
              fontSize: "13px",
            }}
          >
            {chunk.code}
          </SyntaxHighlighter>
        )}
      </div>
    </div>
  );
}

export default CodeViewer;
