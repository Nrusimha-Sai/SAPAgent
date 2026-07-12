import React, { useState } from 'react';
import ChatInterface from './components/ChatInterface';
import ResponseDashboard from './components/ResponseDashboard';
import { analyzeQuery } from './api';
import { Database } from 'lucide-react';

function App() {
  const [response, setResponse] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleQuery = async (query) => {
    setIsLoading(true);
    setError(null);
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
    <div className="min-h-screen bg-sap-dark text-sap-text flex flex-col font-sans">
      {/* Header */}
      <header className="border-b border-sap-border bg-sap-card sticky top-0 z-10">
        <div className="max-w-5xl mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="bg-sap-accent p-2 rounded-lg">
              <Database className="w-6 h-6 text-white" />
            </div>
            <div>
              <h1 className="text-xl font-bold tracking-tight">SAP Analytical AI</h1>
              <p className="text-xs text-sap-text-muted">Enterprise Metadata-Driven Analytics</p>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="flex-1 w-full max-w-5xl mx-auto p-6 flex flex-col gap-8">
        <section className="w-full">
          <ChatInterface onQuerySubmit={handleQuery} isLoading={isLoading} />
        </section>

        <section className="w-full">
          <ResponseDashboard response={response} isLoading={isLoading} error={error} />
        </section>
      </main>
    </div>
  );
}

export default App;
