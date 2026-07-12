import React from 'react';

const DataTable = ({ data }) => {
  if (!data || data.length === 0) return <div className="text-sap-text-muted p-4">No data available.</div>;

  const headers = Object.keys(data[0]);

  return (
    <div className="overflow-x-auto border border-sap-border rounded-lg bg-sap-card">
      <table className="w-full text-left text-sm text-sap-text">
        <thead className="bg-sap-dark text-sap-text-muted font-semibold uppercase">
          <tr>
            {headers.map((header) => (
              <th key={header} className="px-4 py-3 border-b border-sap-border">{header}</th>
            ))}
          </tr>
        </thead>
        <tbody className="divide-y divide-sap-border">
          {data.map((row, idx) => (
            <tr key={idx} className="hover:bg-sap-border/50 transition-colors">
              {headers.map((header) => (
                <td key={`${idx}-${header}`} className="px-4 py-3 whitespace-nowrap">
                  {row[header] !== null ? String(row[header]) : '-'}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};

export default DataTable;
