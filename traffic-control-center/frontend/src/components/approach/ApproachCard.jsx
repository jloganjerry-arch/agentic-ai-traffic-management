import React from 'react';

export function ApproachCard({ approach, vehicle_count, avg_speed, queue_len, density, status }) {
  const isOptimal = (status || 'Optimal') === 'Optimal';

  return (
    <div className="bg-[#151F2D] p-4 rounded-lg border border-[#263548] space-y-3.5">
      <div className="flex items-center justify-between">
        <h3 className="font-bold text-sm text-[#E5E7EB] font-mono tracking-wide">{approach}</h3>
        <span className={`text-[10px] px-2.5 py-0.5 rounded font-mono font-bold border ${
          isOptimal 
            ? 'bg-[#152D20] text-[#22C55E] border-[#166534]' 
            : 'bg-[#2A2015] text-[#F59E0B] border-[#78350F]'
        }`}>
          ● {status || 'Optimal'}
        </span>
      </div>

      <div className="grid grid-cols-2 gap-2 text-xs font-mono">
        <div className="bg-[#0F1720] p-2.5 rounded border border-[#263548]">
          <span className="text-[#94A3B8] block text-[10px] font-semibold uppercase">Vehicles</span>
          <span className="font-mono text-[#E5E7EB] font-bold text-sm">{vehicle_count}</span>
        </div>
        <div className="bg-[#0F1720] p-2.5 rounded border border-[#263548]">
          <span className="text-[#94A3B8] block text-[10px] font-semibold uppercase">Speed</span>
          <span className="font-mono text-[#22B8CF] font-bold text-sm">{avg_speed} <span className="text-[10px] text-[#64748B] font-normal">km/h</span></span>
        </div>
        <div className="bg-[#0F1720] p-2.5 rounded border border-[#263548]">
          <span className="text-[#94A3B8] block text-[10px] font-semibold uppercase">Queue</span>
          <span className="font-mono text-[#F59E0B] font-bold text-sm">{queue_len} <span className="text-[10px] text-[#64748B] font-normal">m</span></span>
        </div>
        <div className="bg-[#0F1720] p-2.5 rounded border border-[#263548]">
          <span className="text-[#94A3B8] block text-[10px] font-semibold uppercase">Density</span>
          <span className="font-mono text-[#E5E7EB] font-bold text-sm">{density} <span className="text-[10px] text-[#64748B] font-normal">v/km</span></span>
        </div>
      </div>
    </div>
  );
}
