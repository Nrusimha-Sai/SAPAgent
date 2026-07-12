import React from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import DataTable from './DataTable';
import KpiCard from './KpiCard';
import ChartComponent from './ChartComponent';
import SkeletonLoader from './SkeletonLoader';
import { Bot, Sparkles, AlertCircle } from 'lucide-react';

const ResponseDashboard = ({ response, isLoading, error }) => {
  if (isLoading) {
    return (
      <motion.div 
        key="loading"
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        exit={{ opacity: 0 }}
      >
        <SkeletonLoader />
      </motion.div>
    );
  }

  if (error) {
    return (
      <motion.div 
        key="error"
        initial={{ y: 20, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        className="bg-sap-danger/10 border border-sap-danger rounded-lg p-6 flex items-start gap-3 shadow-lg"
      >
        <AlertCircle className="w-6 h-6 text-sap-danger flex-shrink-0 mt-0.5" />
        <div>
          <h3 className="text-sap-danger font-semibold mb-1">Error analyzing request</h3>
          <p className="text-sap-text-muted text-sm">{error}</p>
        </div>
      </motion.div>
    );
  }

  if (!response || !response.success || !response.data) {
    return (
      <motion.div 
        key="empty"
        initial={{ opacity: 0, scale: 0.95 }}
        animate={{ opacity: 1, scale: 1 }}
        className="text-center p-12 text-sap-text-muted border border-dashed border-sap-border rounded-xl bg-sap-card/30"
      >
        <Bot className="w-12 h-12 mx-auto mb-3 opacity-50" />
        <p>Ask a question about your Sales or Purchase data.</p>
      </motion.div>
    );
  }

  const { summary, data, metadata } = response.data;
  const isLlmInsight = summary && !summary.startsWith("Metric:") && !summary.startsWith("Analysis results:");

  // Determine what to render based on operation and data
  const renderVisualization = () => {
    if (!data) return null;

    // Single scalar value (sum, avg, count, min, max)
    if ('value' in data) {
      const formattedValue = data.currency ? `${data.value.toLocaleString()} ${data.currency}` : data.value.toLocaleString();
      return (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          <KpiCard 
            title={data.metric || metadata.measure || "Total"} 
            value={formattedValue} 
            subtitle={metadata.period ? `For ${metadata.period.replace('_', ' ')}` : ''} 
          />
        </div>
      );
    }

    // List of items
    if (data.items && Array.isArray(data.items)) {
      if (metadata.operation === 'trend') {
        return <ChartComponent data={data.items} type="line" xKey={metadata.dimension || "Date"} yKey={metadata.measure || "Value"} />;
      }
      if (['top_n', 'bottom_n', 'group_by'].includes(metadata.operation)) {
        return (
          <div className="space-y-6">
            <ChartComponent data={data.items} type="bar" xKey={metadata.dimension} yKey={metadata.measure || "Value"} />
            <DataTable data={data.items} />
          </div>
        );
      }
      // Default to table for retrieve or unhandled lists
      return <DataTable data={data.items} />;
    }

    // Unhandled format fallback
    return <pre className="bg-[#0f172a] p-4 rounded text-xs overflow-auto border border-sap-border">{JSON.stringify(data, null, 2)}</pre>;
  };

  return (
    <motion.div 
      key="content"
      initial={{ y: 30, opacity: 0 }}
      animate={{ y: 0, opacity: 1 }}
      transition={{ duration: 0.5, staggerChildren: 0.1 }}
      className="space-y-6"
    >
      {/* Insight Panel */}
      {summary && (
        <motion.div 
          initial={{ x: -20, opacity: 0 }}
          animate={{ x: 0, opacity: 1 }}
          transition={{ duration: 0.4 }}
          className={`relative p-5 rounded-xl border flex gap-4 shadow-lg ${isLlmInsight ? 'bg-sap-card border-sap-accent/30' : 'bg-sap-dark border-sap-border'}`}
        >
          {metadata?.llm_fallback && (
            <div className="absolute -top-3 -right-2 bg-sap-danger text-white text-[10px] font-bold px-2 py-1 rounded-full shadow-lg flex items-center gap-1 border border-sap-danger/50 animate-pulse">
              <AlertCircle className="w-3 h-3" />
              LLM Rate Limited / Unavailable
            </div>
          )}
          <div className="flex-shrink-0 mt-1">
            {isLlmInsight ? <Sparkles className="w-5 h-5 text-sap-accent" /> : <Bot className="w-5 h-5 text-sap-text-muted" />}
          </div>
          <div>
            <h4 className={`text-sm font-semibold mb-1 tracking-wide ${isLlmInsight ? 'text-sap-accent' : 'text-sap-text-muted'}`}>
              {isLlmInsight ? 'AI Executive Insight' : 'Structured Summary'}
            </h4>
            <p className="text-sap-text leading-relaxed text-sm">{summary}</p>
          </div>
        </motion.div>
      )}

      {/* Visualization Area */}
      <motion.div 
        initial={{ y: 20, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        transition={{ duration: 0.4, delay: 0.2 }}
      >
        <h4 className="text-sap-text-muted text-sm font-medium mb-3 uppercase tracking-wide">Data View</h4>
        {renderVisualization()}
      </motion.div>
    </motion.div>
  );
};

export default ResponseDashboard;
