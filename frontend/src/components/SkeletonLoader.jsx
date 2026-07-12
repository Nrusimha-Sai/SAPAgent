import React from 'react';
import { motion } from 'framer-motion';

const SkeletonLoader = () => {
  return (
    <div className="space-y-6 w-full animate-pulse">
      {/* Insight Panel Skeleton */}
      <div className="p-5 rounded-xl border border-sap-border bg-sap-dark flex gap-4">
        <div className="w-5 h-5 bg-sap-border rounded-full flex-shrink-0 mt-1"></div>
        <div className="flex-1 space-y-3">
          <div className="h-4 bg-sap-border rounded w-1/4"></div>
          <div className="space-y-2">
            <div className="h-3 bg-sap-border/50 rounded w-full"></div>
            <div className="h-3 bg-sap-border/50 rounded w-5/6"></div>
          </div>
        </div>
      </div>

      {/* Visualization Skeleton (Cards) */}
      <div>
        <div className="h-4 bg-sap-border/30 rounded w-24 mb-4"></div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {[1, 2, 3].map((i) => (
            <div key={i} className="bg-sap-card border border-sap-border rounded-xl p-6 h-[140px] flex flex-col justify-center items-center">
              <div className="h-3 bg-sap-border rounded w-20 mb-4"></div>
              <div className="h-8 bg-sap-border rounded w-32 mb-3"></div>
              <div className="h-2 bg-sap-border/50 rounded w-16"></div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default SkeletonLoader;
