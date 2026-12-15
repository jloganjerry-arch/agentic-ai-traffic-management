import React from 'react';
import { Search } from 'lucide-react';
import { soundEffects } from '../../theme/soundEffects';

export function AgentCard({ id, name, alias, status, last_ping, latency_ms, icon: Icon, description, task, stage, decision_id, onInspect }) {
  const isActive = (status || 'ACTIVE').toUpperCase() === 'ACTIVE';

  return (
    <div 
      onClick={() => {
        soundEffects.playClick();
        if (onInspect) onInspect({ id, name, alias, status, last_ping, latency_ms, description, task, stage, decision_id });
      }}
      className="bg-[#151F2D] p-3.5 rounded-xl border border-[#263548] transition-colors space-y-2.5 relative overflow-hidden group cursor-pointer hover:border-[#22B8CF]/60 hover:bg-[#192536]"
    >
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-2">
          {Icon && (
            <div className="p-1.5 rounded-lg border border-[#263548] bg-[#192536] text-[#22B8CF]">
              <Icon className="w-3.5 h-3.5 shrink-0" />
            </div>
          )}
          <div>
            <h3 className="font-semibold text-xs text-[#E5E7EB] leading-tight">{name}</h3>
            {alias && <span className="text-[10px] font-mono text-[#22B8CF]">({alias})</span>}
          </div>
        </div>
        <span className={`text-[9px] px-2 py-0.5 rounded font-mono font-medium border shrink-0 ${
          isActive 
            ? 'bg-[#192536] text-[#22C55E] border-[#22C55E]/30' 
            : 'bg-[#192536] text-[#94A3B8] border-[#263548]'
        }`}>
          {status || 'ACTIVE'}
        </span>
      </div>

      <p className="text-[11px] text-[#94A3B8] leading-relaxed line-clamp-2" title={task || description}>
        {task || description}
      </p>

      {decision_id && (
        <div className="text-[10px] font-mono text-[#22B8CF] bg-[#0F1720] px-2 py-0.5 rounded border border-[#263548] truncate">
          DECISION: {decision_id}
        </div>
      )}

      <div className="flex items-center justify-between text-[10px] text-[#94A3B8] pt-2 border-t border-[#263548]">
        <div className="flex items-center space-x-1.5">
          <span>Stage: <strong className="text-[#E5E7EB]">{stage || 'Monitoring'}</strong></span>
        </div>
        <div className="flex items-center space-x-2">
          <span className="bg-[#0F1720] px-1.5 py-0.5 rounded border border-[#263548] text-[#22B8CF] font-mono">{latency_ms ?? 5}ms</span>
          <span className="text-[#94A3B8] group-hover:text-[#22B8CF] flex items-center space-x-0.5 text-[10px] transition-colors">
            <Search className="w-3 h-3" />
            <span>Details</span>
          </span>
        </div>
      </div>
    </div>
  );
}
