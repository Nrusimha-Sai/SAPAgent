import React from 'react';

const KpiCard = ({ title, value, subtitle }) => {
  return (
    <div className="bg-sap-card border border-sap-border rounded-xl p-6 shadow-lg flex flex-col justify-center items-center text-center hover:border-sap-accent/50 transition-colors">
      <h3 className="text-sap-text-muted text-sm font-medium uppercase tracking-wider mb-2">{title}</h3>
      <div className="text-4xl font-bold text-sap-text tracking-tight">{value}</div>
      {subtitle && <p className="text-sap-text-muted text-xs mt-2">{subtitle}</p>}
    </div>
  );
};

export default KpiCard;
