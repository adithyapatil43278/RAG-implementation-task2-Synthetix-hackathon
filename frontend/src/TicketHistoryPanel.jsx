import React from "react";

const TicketHistoryPanel = ({ tickets, isLoading, error, hasLoaded, panelRef }) => {
  return (
    <div ref={panelRef} className="bg-slate-900/70 border border-slate-800 rounded-2xl p-5 shadow-lg shadow-slate-900/40 h-full flex flex-col">
      <h2 className="text-lg font-semibold text-slate-50 mb-1">Ticket History</h2>
      <p className="text-xs text-slate-400 mb-4">
        Previously processed tickets, sorted by most recent first.
      </p>

      {isLoading && (
        <p className="text-xs text-slate-400 animate-pulse">
          Loading ticket history...
        </p>
      )}

      {!isLoading && error && (
        <p className="text-xs text-rose-300">{error}</p>
      )}

      {!isLoading && !error && !hasLoaded && (
        <p className="text-xs text-slate-500">
          Click "View History" to load processed tickets.
        </p>
      )}

      {!isLoading && !error && hasLoaded && tickets.length === 0 && (
        <p className="text-xs text-slate-500">
          No processed tickets found yet.
        </p>
      )}

      {!isLoading && !error && tickets.length > 0 && (
        <div className="space-y-3 max-h-[420px] overflow-y-auto pr-1">
          {tickets.map((ticket) => (
            <div
              key={ticket.id}
              className="border border-slate-800 rounded-xl p-3 bg-slate-950/60"
            >
              <div className="text-sm font-semibold text-slate-100 mb-2">
                [{ticket.subject || "Untitled ticket"}]
              </div>

              <p className="text-xs text-slate-300 mb-2 leading-snug whitespace-pre-wrap">
                {ticket.description || "No description provided."}
              </p>

              <div className="grid grid-cols-2 md:grid-cols-4 gap-2 text-[11px] mb-3">
                <div>
                  <span className="text-slate-400">Category: </span>
                  <span className="text-slate-100">{ticket.category || "-"}</span>
                </div>
                <div>
                  <span className="text-slate-400">Urgency: </span>
                  <span className="text-slate-100 capitalize">{ticket.urgency || "-"}</span>
                </div>
                <div>
                  <span className="text-slate-400">Confidence: </span>
                  <span className="text-slate-100 capitalize">{ticket.confidence || "-"}</span>
                </div>
                <div>
                  <span className="text-slate-400">Time: </span>
                  <span className="text-slate-100">{ticket.created_at || "-"}</span>
                </div>
              </div>

              <div>
                <div className="text-[11px] uppercase tracking-wide text-slate-400 mb-1">
                  Reply
                </div>
                <pre className="text-xs text-slate-100 bg-slate-900 border border-slate-800 rounded-lg p-2 whitespace-pre-wrap font-sans leading-relaxed">
                  {ticket.reply || "-"}
                </pre>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default TicketHistoryPanel;
