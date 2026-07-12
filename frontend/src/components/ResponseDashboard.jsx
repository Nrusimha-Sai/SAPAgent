import React from 'react';
import DataTable from './DataTable';
import KpiCard from './KpiCard';
import ChartComponent from './ChartComponent';
import { Bot, Sparkles, AlertCircle } from 'lucide-react';

const ResponseDashboard = ({ response, isLoading, error }) => {
  if (isLoading) {
    return (
      <div className="flex flex-col items-center justify-center p-12 text-sap-text-muted space-y-4">
        <div className="w-8 h-8 border-4 border-sap-accent border-t-transparent rounded-full animate-spin"></div>
        <p className="animate-pulse">Analyzing SAP data...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-sap-danger/10 border border-sap-danger rounded-lg p-6 flex items-start gap-3">
        <AlertCircle className="w-6 h-6 text-sap-danger flex-shrink-0 mt-0.5" />
        <div>
          <h3 className="text-sap-danger font-semibold mb-1">Error analyzing request</h3>
          <p className="text-sap-text-muted text-sm">{error}</p>
        </div>
      </div>
    );
  }

  if (!response || !response.success || !response.data) {
    return (
      <div className="text-center p-12 text-sap-text-muted border border-dashed border-sap-border rounded-xl">
        <Bot className="w-12 h-12 mx-auto mb-3 opacity-50" />
        <p>Ask a question about your Sales or Purchase data.</p>
      </div>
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
    <div className="space-y-6">
      {/* Insight Panel */}
      {summary && (
        <div className={`p-5 rounded-xl border flex gap-4 ${isLlmInsight ? 'bg-sap-card border-sap-accent/30' : 'bg-sap-dark border-sap-border'}`}>
          <div className="flex-shrink-0 mt-1">
            {isLlmInsight ? <Sparkles className="w-5 h-5 text-sap-accent" /> : <Bot className="w-5 h-5 text-sap-text-muted" />}
          </div>
          <div>
            <h4 className={`text-sm font-semibold mb-1 ${isLlmInsight ? 'text-sap-accent' : 'text-sap-text-muted'}`}>
              {isLlmInsight ? 'AI Executive Insight' : 'Structured Summary'}
            </h4>
            <p className="text-sap-text leading-relaxed text-sm">{summary}</p>
          </div>
        </div>
      )}

      {/* Visualization Area */}
      <div>
        <h4 className="text-sap-text-muted text-sm font-medium mb-3 uppercase tracking-wide">Data View</h4>
        {renderVisualization()}
      </div>
    </div>
  );
};

export default ResponseDashboard;
