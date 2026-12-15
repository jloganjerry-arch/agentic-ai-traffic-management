import React from 'react';
import { useSignalStatus } from '../../api/queries/useSignalStatus';
import { useSignalsWebSocket } from '../../hooks/useSignalsWebSocket';
import { TrafficCone } from 'lucide-react';

export function SimpleSignalStatus() {
  const { data: initialResponse } = useSignalStatus();
  const initialSignals = initialResponse?.signals || (Array.isArray(initialResponse) ? initialResponse : []);
  const signals = useSignalsWebSocket(initialSignals);

  const northSignal = signals.find((s) => s.direction === 'North') || { state: 'GREEN', timer_remaining: 18 };
  const southSignal = signals.find((s) => s.direction === 'South') || { state: 'GREEN', timer_remaining: 18 };
  const eastSignal = signals.find((s) => s.direction === 'East') || { state: 'RED', timer_remaining: 24 };
  const westSignal = signals.find((s) => s.direction === 'West') || { state: 'RED', timer_remaining: 24 };

  const isNorthSouthGreen = (northSignal.state || 'GREEN').toUpperCase() === 'GREEN' || (northSignal.state || '').toUpperCase() === 'YELLOW';
  const isEastWestGreen = !isNorthSouthGreen;

  return (
    <div className="bg-[#151F2D] border border-[#263548] rounded-xl p-4 space-y-3.5 select-none">
      <div className="flex items-center justify-between border-b border-[#263548] pb-2.5">
        <div className="flex items-center space-x-2">
          <div className="p-1.5 rounded-lg bg-[#192536] text-[#22B8CF] border border-[#263548]">
            <TrafficCone className="w-4 h-4" />
          </div>
          <div>
            <h3 className="text-xs font-bold uppercase tracking-wider text-[#E5E7EB]">
              Intersection Signal Phasing Status
            </h3>
            <p className="text-[11px] text-[#94A3B8]">
              Live signal indications for arterial approaches
            </p>
          </div>
        </div>

        <span className="text-[10px] font-mono text-[#94A3B8] bg-[#0F1720] px-2 py-0.5 rounded border border-[#263548]">
          SYNC: 1 Hz TraCI
        </span>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
        {/* North-South Corridor Card */}
        <div
          className={`p-3.5 rounded-lg border transition-colors ${
            isNorthSouthGreen
              ? 'bg-[#192536] border-[#22C55E]/50'
              : 'bg-[#0F1720] border-[#263548]'
          }`}
        >
          <div className="flex items-center justify-between mb-2">
            <div>
              <span className="text-[10px] font-mono text-[#94A3B8] uppercase">
                Arterial Link
              </span>
              <h4 className="text-xs font-bold text-[#E5E7EB]">North ⇄ South Roads</h4>
            </div>

            <span
              className={`text-[10px] font-mono font-bold px-2 py-0.5 rounded border ${
                isNorthSouthGreen
                  ? 'bg-[#151F2D] text-[#22C55E] border-[#22C55E]/40'
                  : 'bg-[#151F2D] text-[#EF4444] border-[#EF4444]/40'
              }`}
            >
              {isNorthSouthGreen ? '● GREEN (GO)' : '● RED (WAIT)'}
            </span>
          </div>

          <div className="flex items-center justify-between pt-2 border-t border-[#263548]/60 text-xs">
            <span className="text-[#94A3B8]">
              {isNorthSouthGreen ? 'Yellow clearance in:' : 'Green phase in:'}
            </span>
            <span className={`font-mono text-sm font-bold ${isNorthSouthGreen ? 'text-[#22C55E]' : 'text-[#E5E7EB]'}`}>
              {isNorthSouthGreen ? northSignal.timer_remaining || 18 : eastSignal.timer_remaining || 24}s
            </span>
          </div>
        </div>

        {/* East-West Corridor Card */}
        <div
          className={`p-3.5 rounded-lg border transition-colors ${
            isEastWestGreen
              ? 'bg-[#192536] border-[#22C55E]/50'
              : 'bg-[#0F1720] border-[#263548]'
          }`}
        >
          <div className="flex items-center justify-between mb-2">
            <div>
              <span className="text-[10px] font-mono text-[#94A3B8] uppercase">
                Cross Boulevard
              </span>
              <h4 className="text-xs font-bold text-[#E5E7EB]">East ⇄ West Roads</h4>
            </div>

            <span
              className={`text-[10px] font-mono font-bold px-2 py-0.5 rounded border ${
                isEastWestGreen
                  ? 'bg-[#151F2D] text-[#22C55E] border-[#22C55E]/40'
                  : 'bg-[#151F2D] text-[#EF4444] border-[#EF4444]/40'
              }`}
            >
              {isEastWestGreen ? '● GREEN (GO)' : '● RED (WAIT)'}
            </span>
          </div>

          <div className="flex items-center justify-between pt-2 border-t border-[#263548]/60 text-xs">
            <span className="text-[#94A3B8]">
              {isEastWestGreen ? 'Yellow clearance in:' : 'Green phase in:'}
            </span>
            <span className={`font-mono text-sm font-bold ${isEastWestGreen ? 'text-[#22C55E]' : 'text-[#E5E7EB]'}`}>
              {isEastWestGreen ? eastSignal.timer_remaining || 18 : northSignal.timer_remaining || 24}s
            </span>
          </div>
        </div>
      </div>
    </div>
  );
}
