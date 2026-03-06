import React, { useState, useRef } from "react";
import TicketForm from "./TicketForm.jsx";
import AnalysisPanel from "./AnalysisPanel.jsx";
import ReplyPanel from "./ReplyPanel.jsx";
import SourcesPanel from "./SourcesPanel.jsx";
import TicketHistoryPanel from "./TicketHistoryPanel.jsx";

const API_BASE =
  import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

const App = () => {
  const [analysis, setAnalysis] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);
  const [historyTickets, setHistoryTickets] = useState([]);
  const [historyLoading, setHistoryLoading] = useState(false);
  const [historyError, setHistoryError] = useState(null);
  const [historyLoaded, setHistoryLoaded] = useState(false);
  const historyRef = useRef(null);

  const handleSubmitTicket = async (ticket) => {
    setIsLoading(true);
    setError(null);
    setAnalysis(null);
    try {
      const res = await fetch(`${API_BASE}/analyze_ticket`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify(ticket)
      });

      if (!res.ok) {
        const text = await res.text();
        throw new Error(
          `Backend error (${res.status}): ${text || "unknown error"}`
        );
      }

      const data = await res.json();
      setAnalysis(data);
    } catch (err) {
      console.error(err);
      setError(err.message || "Failed to analyze ticket.");
    } finally {
      setIsLoading(false);
    }
  };

  const handleViewHistory = async () => {
    setHistoryLoading(true);
    setHistoryError(null);
    // Scroll to the history panel immediately when user clicks View History
    historyRef.current?.scrollIntoView({ behavior: "smooth", block: "start" });
    try {
      const res = await fetch(`${API_BASE}/tickets`);
      if (!res.ok) {
        const text = await res.text();
        throw new Error(
          `Backend error (${res.status}): ${text || "unknown error"}`
        );
      }

      const data = await res.json();
      setHistoryTickets(Array.isArray(data) ? data : []);
      setHistoryLoaded(true);
    } catch (err) {
      console.error(err);
      setHistoryError(err.message || "Failed to load ticket history.");
      setHistoryLoaded(true);
    } finally {
      setHistoryLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-b from-slate-950 via-slate-950 to-slate-900 text-slate-50">
      <div className="max-w-6xl mx-auto px-4 py-6 md:py-8">
        <header className="flex flex-col md:flex-row md:items-center md:justify-between gap-3 mb-6">
          <div>
            <h1 className="text-2xl md:text-3xl font-semibold tracking-tight text-white">
              Customer Support AI
            </h1>
            <p className="text-xs md:text-sm text-slate-400 mt-1">
              Triage support tickets, retrieve knowledge base context, and draft grounded replies.
            </p>
          </div>
          <div className="flex items-center gap-3 text-[11px] text-slate-400">
            <span className="inline-flex items-center gap-1 rounded-full bg-slate-900/80 border border-slate-700 px-3 py-1">
              <span className="h-1.5 w-1.5 rounded-full bg-emerald-400 animate-pulse" />
              FastAPI · React · RAG
            </span>
            <button
              type="button"
              onClick={handleViewHistory}
              disabled={historyLoading}
              className="inline-flex items-center justify-center rounded-lg border border-slate-700 bg-slate-900/80 px-3 py-1 text-[11px] font-semibold text-slate-200 hover:bg-slate-800"
            >
              {historyLoading ? "Loading..." : "View History"}
            </button>
          </div>
        </header>

        {error && (
          <div className="mb-4 rounded-xl border border-rose-700 bg-rose-950/60 px-3 py-2 text-xs text-rose-100">
            {error}
          </div>
        )}

        <div className="grid gap-4 md:gap-5 md:grid-cols-3 mb-4">
          <div className="md:col-span-1">
            <TicketForm onSubmit={handleSubmitTicket} isLoading={isLoading} />
          </div>
          <div className="md:col-span-2 grid gap-4 md:grid-cols-2">
            <AnalysisPanel analysis={analysis} isLoading={isLoading} />
            <ReplyPanel analysis={analysis} isLoading={isLoading} />
          </div>
        </div>

        <div className="mt-4">
          <SourcesPanel analysis={analysis} isLoading={isLoading} />
        </div>

        <div className="mt-4">
          <TicketHistoryPanel
            tickets={historyTickets}
            isLoading={historyLoading}
            error={historyError}
            hasLoaded={historyLoaded}
            panelRef={historyRef}
          />
        </div>
      </div>
    </div>
  );
};

export default App;

