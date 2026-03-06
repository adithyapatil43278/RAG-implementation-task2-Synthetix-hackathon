import React, { useState } from "react";

const TicketForm = ({ onSubmit, isLoading }) => {
  const [subject, setSubject] = useState("");
  const [description, setDescription] = useState("");

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!subject.trim() || !description.trim()) return;
    onSubmit({ subject: subject.trim(), description: description.trim() });
  };

  return (
    <div className="bg-slate-900/70 border border-slate-800 rounded-2xl p-5 shadow-lg shadow-slate-900/40 h-full flex flex-col">
      <h2 className="text-lg font-semibold text-slate-50 mb-1">Ticket Input</h2>
      <p className="text-xs text-slate-400 mb-4">
        Enter a customer support ticket and let the AI classify, retrieve context, and draft a reply.
      </p>
      <form onSubmit={handleSubmit} className="space-y-3 flex-1 flex flex-col">
        <div className="space-y-1">
          <label className="text-xs font-medium text-slate-300">Subject</label>
          <input
            type="text"
            value={subject}
            onChange={(e) => setSubject(e.target.value)}
            placeholder="Customer cannot log in to their account"
          />
        </div>
        <div className="space-y-1 flex-1 flex flex-col">
          <label className="text-xs font-medium text-slate-300">Description</label>
          <textarea
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            placeholder="Include as much detail as possible about the issue..."
            className="min-h-[140px] resize-none flex-1"
          />
        </div>
        <div className="pt-1">
          <button
            type="submit"
            disabled={isLoading}
            className="inline-flex items-center justify-center gap-2 rounded-lg bg-brand-600 hover:bg-brand-500 px-4 py-2 text-sm font-semibold text-white shadow shadow-brand-600/40 w-full"
          >
            {isLoading ? "Analyzing ticket..." : "Analyze Ticket"}
          </button>
        </div>
      </form>
    </div>
  );
};

export default TicketForm;

