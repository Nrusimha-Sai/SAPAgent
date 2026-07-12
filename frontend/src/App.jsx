import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import ChatInterface from './components/ChatInterface';
import ResponseDashboard from './components/ResponseDashboard';
import { analyzeQuery } from './api';
import { Database, AlertTriangle, X } from 'lucide-react';

function App() {
  const [response, setResponse] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);
  const [showSnackbar, setShowSnackbar] = useState(false);

  useEffect(() => {
    if (response?.data?.metadata?.llm_fallback) {
      setShowSnackbar(true);
      const timer = setTimeout(() => setShowSnackbar(false), 6000);
      return () => clearTimeout(timer);
    }
  }, [response]);

  const handleQuery = async (query) => {
    setIsLoading(true);
    setError(null);
    setShowSnackbar(false);
    try {
      const res = await analyzeQuery(query);
      setResponse(res);
    } catch (err) {
      console.error(err);
      setError(err.response?.data?.detail || err.message || 'An unexpected error occurred.');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-sap-dark text-sap-text flex flex-col font-sans overflow-hidden">
      {/* Header */}
      <motion.header 
        initial={{ y: -50, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        transition={{ duration: 0.5, ease: "easeOut" }}
        className="border-b border-sap-border bg-sap-card/80 backdrop-blur-md sticky top-0 z-20"
      >
        <div className="max-w-5xl mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <motion.div 
              whileHover={{ rotate: 180, scale: 1.1 }}
              transition={{ duration: 0.3 }}
              className="bg-sap-accent p-2 rounded-lg shadow-lg shadow-sap-accent/20"
            >
              <Database className="w-6 h-6 text-white" />
            </motion.div>
            <div>
              <h1 className="text-xl font-bold tracking-tight text-transparent bg-clip-text bg-gradient-to-r from-white to-sap-text-muted">SAP Analytical AI</h1>
              <p className="text-xs text-sap-accent font-medium tracking-wide uppercase mt-0.5">Enterprise Metadata Analytics</p>
            </div>
          </div>
        </div>
      </motion.header>

      {/* Main Content */}
      <main className="flex-1 w-full max-w-5xl mx-auto p-4 md:p-6 flex flex-col gap-8 relative">
        <motion.section 
          initial={{ y: 20, opacity: 0 }}
          animate={{ y: 0, opacity: 1 }}
          transition={{ duration: 0.5, delay: 0.2 }}
          className="w-full z-10"
        >
          <ChatInterface onQuerySubmit={handleQuery} isLoading={isLoading} />
        </motion.section>

        <section className="w-full relative min-h-[400px]">
          <ResponseDashboard response={response} isLoading={isLoading} error={error} />
        </section>
      </main>

      {/* Snackbar Notification */}
      <AnimatePresence>
        {showSnackbar && (
          <motion.div
            initial={{ y: 50, opacity: 0, scale: 0.9 }}
            animate={{ y: 0, opacity: 1, scale: 1 }}
            exit={{ y: 50, opacity: 0, scale: 0.9 }}
            transition={{ type: "spring", stiffness: 400, damping: 25 }}
            className="fixed bottom-6 left-1/2 -translate-x-1/2 z-50 flex items-center gap-3 bg-sap-card border border-sap-danger shadow-2xl shadow-sap-danger/20 rounded-lg py-3 px-4 min-w-[320px] max-w-md"
          >
            <div className="bg-sap-danger/20 p-1.5 rounded-full flex-shrink-0">
              <AlertTriangle className="w-5 h-5 text-sap-danger" />
            </div>
            <div className="flex-1">
              <h4 className="text-sm font-bold text-sap-text">LLM Unavailable</h4>
              <p className="text-xs text-sap-text-muted mt-0.5 leading-snug">
                Rate limit exceeded. Using internal fallback parser.
              </p>
            </div>
            <button 
              onClick={() => setShowSnackbar(false)}
              className="p-1 hover:bg-sap-border rounded text-sap-text-muted transition-colors"
            >
              <X className="w-4 h-4" />
            </button>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}

export default App;
