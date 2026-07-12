import React, { useState } from 'react';
import { motion } from 'framer-motion';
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
    <motion.div 
      initial={{ opacity: 0, scale: 0.95 }}
      animate={{ opacity: 1, scale: 1 }}
      transition={{ duration: 0.4 }}
      className="bg-sap-card/80 backdrop-blur border border-sap-border rounded-xl p-5 shadow-2xl"
    >
      <form onSubmit={handleSubmit} className="flex flex-col gap-3">
        <label htmlFor="query" className="text-sap-text-muted text-sm font-semibold px-1 uppercase tracking-wide">
          Ask SAP Analytical AI
        </label>
        <div className="relative group">
          <textarea
            id="query"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="e.g., Show me the total revenue this month..."
            className="w-full bg-sap-dark/80 text-sap-text border border-sap-border rounded-lg p-4 pr-14 focus:outline-none focus:border-sap-accent focus:ring-1 focus:ring-sap-accent transition-all resize-none min-h-[90px] group-hover:border-sap-border/80 shadow-inner"
            disabled={isLoading}
          />
          <motion.button
            whileHover={!isLoading && query.trim() ? { scale: 1.1, backgroundColor: '#0284c7' } : {}}
            whileTap={!isLoading && query.trim() ? { scale: 0.9 } : {}}
            type="submit"
            disabled={!query.trim() || isLoading}
            className="absolute right-3 bottom-3 p-2.5 bg-sap-accent text-white rounded-md disabled:opacity-50 disabled:cursor-not-allowed shadow-md transition-all"
          >
            {isLoading ? <Loader2 className="w-5 h-5 animate-spin" /> : <Send className="w-5 h-5" />}
          </motion.button>
        </div>
      </form>
      <div className="mt-4 flex gap-2 overflow-x-auto pb-2 scrollbar-hide">
        {['Show average revenue per order', 'Show the maximum sales order value this month', 'Show all purchase orders today'].map((suggestion, idx) => (
          <motion.button
            key={suggestion}
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: 0.1 * idx }}
            whileHover={{ scale: 1.05, y: -2 }}
            whileTap={{ scale: 0.95 }}
            onClick={() => setQuery(suggestion)}
            className="flex-shrink-0 text-xs font-medium text-sap-text-muted bg-sap-dark/50 hover:bg-sap-border/80 hover:text-white border border-sap-border px-4 py-2 rounded-full transition-colors whitespace-nowrap shadow-sm"
          >
            {suggestion}
          </motion.button>
        ))}
      </div>
    </motion.div>
  );
};

export default ChatInterface;
