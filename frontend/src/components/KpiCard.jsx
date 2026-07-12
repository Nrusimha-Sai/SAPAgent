import React from 'react';
import { motion } from 'framer-motion';

const KpiCard = ({ title, value, subtitle }) => {
  return (
    <motion.div 
      initial={{ scale: 0.9, opacity: 0 }}
      animate={{ scale: 1, opacity: 1 }}
      whileHover={{ y: -5, scale: 1.02 }}
      transition={{ type: "spring", stiffness: 300, damping: 20 }}
      className="bg-sap-card border border-sap-border rounded-xl p-6 shadow-lg flex flex-col justify-center items-center text-center hover:border-sap-accent/50 hover:shadow-sap-accent/10 hover:shadow-xl transition-all"
    >
      <h3 className="text-sap-text-muted text-sm font-medium uppercase tracking-wider mb-2">{title}</h3>
      <div className="text-4xl font-bold text-sap-text tracking-tight">{value}</div>
      {subtitle && <p className="text-sap-text-muted text-xs mt-2">{subtitle}</p>}
    </motion.div>
  );
};

export default KpiCard;
