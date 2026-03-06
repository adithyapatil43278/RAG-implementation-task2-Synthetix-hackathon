import React from "react";

const scoreToColor = (score) => {
  if (score >= 0.75) return "text-emerald-400";
  if (score >= 0.45) return "text-amber-300";
  return "text-rose-300";
};

const SourcesPanel = ({ analysis, isLoading }) => {
  const sources = analysis?.sources || [];

  return (
    <div className="bg-slate-900/70 border border-slate-800 rounded-2xl p-5 shadow-lg shadow-slate-900/40 h-full flex flex-col">
      <h2 className="text-lg font-semibold text-slate-50 mb-1">Sources</h2>
      <p className="text-xs text-slate-400 mb-4">
        Top knowledge base articles retrieved by embeddings and FAISS, sorted by similarity.
      </p>

      {isLoading && (
        <p className="text-xs text-slate-400 animate-pulse">
          Retrieving and reranking KB documents...
        </p>
      )}

      {!isLoading && sources.length === 0 && (
        <p className="text-xs text-slate-500">
          Retrieved KB snippets will appear here after analysis.
        </p>
      )}

      {!isLoading && sources.length > 0 && (
        <div className="space-y-3 overflow-auto">
          {sources.map((source, idx) => (
            <div
              key={`${source.document}-${idx}`}
              className="border border-slate-800 rounded-xl p-3 bg-slate-950/60"
            >
              <div className="flex items-center justify-between gap-2 mb-1">
                <div className="text-xs font-semibold text-slate-100 truncate">
                  {source.document}
                </div>
                <div className={`text-[11px] font-mono ${scoreToColor(source.score)}`}>
                  {source.score.toFixed(3)}
                </div>
              </div>
              <p className="text-xs text-slate-300 leading-snug">
                {source.snippet}
              </p>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default SourcesPanel;

