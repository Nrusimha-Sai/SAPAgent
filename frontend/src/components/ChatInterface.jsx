import React, { useState } from 'react';
import { Send, Loader2 } from 'lucide-react';

const ChatInterface = ({ onQuerySubmit, isLoading }) => {
  const [query, setQuery] = useState('');

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!query.trim() || isLoading) return;
    onQuerySubmit(query.trim());
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  };

  return (
    <div className="bg-sap-card border border-sap-border rounded-xl p-4 shadow-xl">
      <form onSubmit={handleSubmit} className="flex flex-col gap-3">
        <label htmlFor="query" className="text-sap-text-muted text-sm font-medium px-1">
          Ask SAP Analytical AI
        </label>
        <div className="relative">
          <textarea
            id="query"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="e.g., Show me the total revenue this month..."
            className="w-full bg-sap-dark text-sap-text border border-sap-border rounded-lg p-4 pr-14 focus:outline-none focus:border-sap-accent focus:ring-1 focus:ring-sap-accent transition-all resize-none min-h-[80px]"
            disabled={isLoading}
          />
          <button
            type="submit"
            disabled={!query.trim() || isLoading}
            className="absolute right-3 bottom-3 p-2 bg-sap-accent text-white rounded-md hover:bg-sap-accent-hover disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            {isLoading ? <Loader2 className="w-5 h-5 animate-spin" /> : <Send className="w-5 h-5" />}
          </button>
        </div>
      </form>
      <div className="mt-3 flex gap-2 overflow-x-auto pb-2 scrollbar-hide">
        {['Total sales this year', 'Top 5 customers by revenue', 'Show all purchase orders today'].map((suggestion) => (
          <button
            key={suggestion}
            onClick={() => setQuery(suggestion)}
            className="flex-shrink-0 text-xs text-sap-text-muted bg-sap-dark hover:bg-sap-border border border-sap-border px-3 py-1.5 rounded-full transition-colors whitespace-nowrap"
          >
            {suggestion}
          </button>
        ))}
      </div>
    </div>
  );
};

export default ChatInterface;
