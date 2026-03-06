import React from "react";

const ReplyPanel = ({ analysis, isLoading }) => {
  return (
    <div className="bg-slate-900/70 border border-slate-800 rounded-2xl p-5 shadow-lg shadow-slate-900/40 h-full flex flex-col">
      <h2 className="text-lg font-semibold text-slate-50 mb-1">Suggested Reply</h2>
      <p className="text-xs text-slate-400 mb-4">
        Grounded response generated from the retrieved knowledge base documents.
      </p>

      {isLoading && (
        <p className="text-xs text-slate-400 animate-pulse">
          Drafting reply with llama-3.1-8b-instant...
        </p>
      )}

      {!isLoading && !analysis && (
        <p className="text-xs text-slate-500">
          The AI reply will appear here after you analyze a ticket.
        </p>
      )}

      {!isLoading && analysis && (
        <div className="relative flex-1">
          <div className="absolute inset-0 rounded-xl bg-gradient-to-br from-brand-500/10 via-slate-900 to-slate-900 pointer-events-none" />
          <pre className="relative text-sm text-slate-100 bg-slate-950/60 border border-slate-800 rounded-xl p-3 whitespace-pre-wrap leading-relaxed font-sans h-full overflow-auto">
            {analysis.draft_reply || "—"}
          </pre>
        </div>
      )}
    </div>
  );
};

export default ReplyPanel;

