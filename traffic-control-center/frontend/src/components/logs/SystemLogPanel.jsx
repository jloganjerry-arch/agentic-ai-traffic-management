import React from 'react';
import { SectionCard } from '../layout/SectionCard';
import { useLogsWebSocket } from '../../hooks/useLogsWebSocket';
import { Terminal } from 'lucide-react';

export function SystemLogPanel() {
  const initialLogs = [
    { timestamp: new Date().toLocaleTimeString(), level: 'INFO', source: 'SupervisorAgent', message: 'System initialization complete. Pipeline ready.' }
  ];
  
  // Real-time WebSocket log stream (not polled)
  const logs = useLogsWebSocket(initialLogs);

  return (
    <SectionCard
      title="System & Agent Event Logs (Live Stream)"
      icon={Terminal}
      action={
        <div className="flex items-center space-x-2 text-[11px] font-mono bg-[#192536] text-[#22B8CF] px-2.5 py-1 rounded border border-[#263548]">
          <span className="w-1.5 h-1.5 rounded-full bg-[#22C55E]"></span>
          <span>WS STREAM NOMINAL</span>
        </div>
      }
    >
      <div className="h-[220px] overflow-y-auto bg-[#0F1720] p-3 rounded-lg border border-[#263548] font-mono text-xs space-y-2">
        {logs.map((log, idx) => (
          <div key={idx} className="flex items-start space-x-2.5 text-[11px] leading-relaxed">
            <span className="text-[#64748B] font-medium shrink-0">[{log.timestamp}]</span>
            <span className={`px-1.5 py-0.2 rounded text-[9px] font-bold shrink-0 ${
              log.level === 'INFO'
                ? 'bg-[#192536] text-[#22B8CF] border border-[#263548]'
                : (log.level === 'WARN'
                    ? 'bg-[#2A2015] text-[#F59E0B] border border-[#78350F]'
                    : 'bg-[#241216] text-[#EF4444] border border-[#991B1B]')
            }`}>
              {log.level}
            </span>
            <span className="text-[#22B8CF] font-medium shrink-0">&lt;{log.source}&gt;</span>
            <span className="text-[#E5E7EB] break-all">{log.message}</span>
          </div>
        ))}
      </div>
    </SectionCard>
  );
}
