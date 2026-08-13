import React, { useState } from "react";
import { explain } from "../api/client";
import ReactMarkdown from "react-markdown";

function ChatPanel({ repoId, onCitationClick }) {
  const [question, setQuestions] = useState("");
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!repoId || !question.trim()) return;

    const userMsg = { role: "user", content: question };
    const currentQuestion = question;

    setMessages((prev) => [...prev, userMsg]);
    setQuestions("");
    setLoading(true);

    try {
      const data = await explain(currentQuestion, repoId);
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: data.answer,
          sources: data.sources,
        },
      ]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: "Something went wrong answering that.",
          sources: [],
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex flex-col h-full border border-white/10 w-96 flex-shrink-0">
      <div className="px-4 py-3 border-b border-white/10">
        <h2 className="font-mono text-sm text-white">
          Ask about this codebase...
        </h2>
      </div>

      <div className="flex-1 overflow-y-auto px-4 py-3 min-w-0 flex flex-col gap-3">
        {messages.length === 0 && (
          <p className="text-muted text-xs font-mono">
            // ask a question to get started
          </p>
        )}

        {messages.map((m, i) => (
          <div
            className={
              m.role === "user" ? "self-end max-w-[85%]" : "max-w-[95%] w-full"
            }
          >
            <div
              className={`rounded-lg px-3 py-2 text-sm break-words ${
                m.role === "user"
                  ? "bg-accent text-bg"
                  : "bg-panel text-white border border-white/10"
              }`}
            >
              {m.role === "assistant" ? (
                <div className="prose prose-invert prose-sm max-w-none">
                  <ReactMarkdown>{m.content}</ReactMarkdown>
                </div>
              ) : (
                m.content
              )}
            </div>
            {m.sources && m.sources.length > 0 && (
              <div className="flex flex-wrap gap-1 mt-2">
                {m.sources.map((s, j) => (
                  <button
                    key={j}
                    onClick={() => onCitationClick(s)}
                    className="font-mono text-[10px] text-accent bg-accent/10 hover:bg-accent/20 px-2 py-1 rounded max-w-full truncate"
                  >
                    {s.path}:{s.start_line}
                  </button>
                ))}
              </div>
            )}
          </div> /* FIX 2: Removed dangling semicolon from here */
        ))}

        {loading && (
          <p className="text-muted text-xs font-mono">// thinking…</p>
        )}
      </div>

      <form
        onSubmit={handleSubmit}
        className="p-3 border-t border-white/10 flex gap-2"
      >
        <input
          value={question}
          onChange={(e) => setQuestions(e.target.value)}
          placeholder={repoId ? "How does auth work?" : "Select a repo first"}
          disabled={!repoId}
          className="flex-1 bg-black/30 text-sm text-white px-3 py-2 rounded-md border border-white/10 focus:border-accent focus:outline-none disabled:opacity-50"
        />
        <button
          type="submit"
          disabled={!repoId || loading}
          className="bg-accent text-bg text-sm font-medium px-3 py-2 rounded-md hover:opacity-90 disabled:opacity-50"
        >
          Ask
        </button>
      </form>
    </div>
  );
}

export default ChatPanel;
