import React from 'react';
import { SectionCard } from '../layout/SectionCard';
import { useDatasetPreview } from '../../api/queries/useDatasetPreview';
import { Database } from 'lucide-react';

export function DatasetTable() {
  const { data: dataset } = useDatasetPreview();
  const columns = dataset?.columns ?? ['timestamp', 'junction_id', 'vehicle_count', 'avg_speed', 'queue_length', 'signal_phase'];
  const rows = dataset?.rows ?? [];

  return (
    <SectionCard title="Dataset Telemetry Stream (dataset_v2.5)" icon={Database}>
      <div className="overflow-x-auto rounded border border-[#263548]">
        <table className="w-full text-left text-xs font-mono">
          <thead className="bg-[#0F1720] text-[#94A3B8] border-b border-[#263548]">
            <tr>
              {columns.map((col, idx) => (
                <th key={idx} className="px-4 py-2.5 uppercase font-medium">{col}</th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-[#263548] bg-[#151F2D]">
            {rows.map((row, rIdx) => (
              <tr key={rIdx} className="hover:bg-[#192536] transition-colors">
                {row.map((cell, cIdx) => (
                  <td key={cIdx} className="px-4 py-2.5 text-[#E5E7EB]">{cell}</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </SectionCard>
  );
}
