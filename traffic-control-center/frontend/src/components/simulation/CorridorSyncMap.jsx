import React from 'react';
import { Waves } from 'lucide-react';
import { StatusBadge } from '../layout/StatusBadge';

/**
 * Displays live junction phase & approach corridor telemetry derived strictly from backend state.
 */
export function CorridorSyncMap({ overview, approaches = [], signals = [] }) {
  const currentPhase = overview?.current_signal_phase || '—';
  const signalMode = overview?.signal_mode || 'paired_corridor';
  const isEmergency = overview?.ai_control_mode === 'EMERGENCY_GREEN_CORRIDOR';

  const corridors = [
    {
      id: 'NS-ARTERIAL',
      name: 'North ⇄ South Arterial',
      approaches: approaches.filter((a) =>
        a.approach?.toLowerCase().includes('north') || a.approach?.toLowerCase().includes('south')
      ),
      signals: signals.filter((s) =>
        s.direction?.toLowerCase() === 'north' || s.direction?.toLowerCase() === 'south'
      ),
    },
    {
      id: 'EW-BOULEVARD',
      name: 'East ⇄ West Cross Corridor',
      approaches: approaches.filter((a) =>
        a.approach?.toLowerCase().includes('east') || a.approach?.toLowerCase().includes('west')
      ),
      signals: signals.filter((s) =>
        s.direction?.toLowerCase() === 'east' || s.direction?.toLowerCase() === 'west'
      ),
    },
  ];

  return (
    <div className="bg-[#11161D] border border-[#273242] rounded-xl p-5 space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[#273242] pb-3">
        <div className="flex items-center gap-2.5">
          <div className="p-1.5 rounded-lg bg-[#171E28] border border-[#273242] text-[#60A5FA]">
            <Waves className="w-4 h-4" />
          </div>
          <div>
            <h3 className="text-sm font-semibold text-[#F3F4F6]">
              Corridor Synchronization Summary
            </h3>
            <p className="text-xs text-[#9CA3AF]">
              Live arterial vs cross-street flow state from SUMO TraCI
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <StatusBadge variant={isEmergency ? 'danger' : 'info'}>
            {signalMode === 'one_by_one' ? '4-Phase Isolated' : '2-Phase Paired'}
          </StatusBadge>
          <StatusBadge variant="neutral">{currentPhase}</StatusBadge>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {corridors.map((corridor) => {
          const vehTotal = corridor.approaches.reduce((sum, a) => sum + (a.vehicle_count || 0), 0);
          const queueTotal = corridor.approaches.reduce((sum, a) => sum + (a.queue_len || 0), 0).toFixed(1);
          const avgSpd =
            corridor.approaches.length > 0
              ? (
                  corridor.approaches.reduce((sum, a) => sum + (a.avg_speed || 0), 0) /
                  corridor.approaches.length
                ).toFixed(1)
              : '—';

          return (
            <div
              key={corridor.id}
              className="bg-[#171E28] border border-[#273242] rounded-lg p-4 space-y-3"
            >
              <div className="flex items-center justify-between">
                <span className="text-sm font-semibold text-[#F3F4F6]">{corridor.name}</span>
                <span className="text-xs font-mono text-[#6B7280]">{corridor.id}</span>
              </div>

              <div className="grid grid-cols-3 gap-2.5 text-sm">
                <div className="bg-[#11161D] p-3 rounded border border-[#273242]">
                  <span className="text-xs text-[#9CA3AF] block">Vehicles</span>
                  <span className="font-mono font-semibold text-[#F3F4F6]">{vehTotal}</span>
                </div>
                <div className="bg-[#11161D] p-3 rounded border border-[#273242]">
                  <span className="text-xs text-[#9CA3AF] block">Avg Speed</span>
                  <span className="font-mono font-semibold text-[#60A5FA]">{avgSpd} km/h</span>
                </div>
                <div className="bg-[#11161D] p-3 rounded border border-[#273242]">
                  <span className="text-xs text-[#9CA3AF] block">Total Queue</span>
                  <span className="font-mono font-semibold text-[#F59E0B]">{queueTotal} m</span>
                </div>
              </div>

              <div className="flex flex-wrap gap-2 pt-2 border-t border-[#273242]">
                {corridor.signals.map((sig) => (
                  <div
                    key={sig.signal_id || sig.direction}
                    className="flex items-center gap-1.5 text-sm font-mono bg-[#11161D] px-3 py-1.5 rounded border border-[#273242]"
                  >
                    <span className="text-[#9CA3AF]">{sig.direction}:</span>
                    <span
                      className={
                        sig.state === 'GREEN'
                          ? 'text-[#22C55E] font-semibold'
                          : sig.state === 'YELLOW'
                          ? 'text-[#F59E0B] font-semibold'
                          : 'text-[#EF4444] font-semibold'
                      }
                    >
                      {sig.state}
                    </span>
                    <span className="text-[#6B7280]">
                      ({sig.remaining_time ?? sig.timer_remaining ?? 0}s)
                    </span>
                  </div>
                ))}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
