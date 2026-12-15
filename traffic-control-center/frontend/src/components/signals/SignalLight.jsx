import React, { useEffect, useRef } from 'react';
import { Siren } from 'lucide-react';
import { CircularSignalTimer } from './CircularSignalTimer';
import { StatusBadge } from '../layout/StatusBadge';
import { soundEffects } from '../../theme/soundEffects';

export function SignalLight({
  signal_id,
  direction,
  state,
  timer_remaining,
  remaining_time,
  mode,
  max_timer = 35,
  phase_id,
  adaptive_action,
  adaptive_reason,
}) {
  const isEmergencyMode =
    mode === 'EMERGENCY_GREEN_CORRIDOR' || mode === 'Emergency Green Corridor';
  const normalizedState = (state || 'RED').toUpperCase();
  const displayRemaining = remaining_time ?? timer_remaining ?? 0;
  const prevStateRef = useRef(normalizedState);

  useEffect(() => {
    if (prevStateRef.current !== normalizedState) {
      if (isEmergencyMode) {
        soundEffects.playEmergencySiren();
      } else if (normalizedState === 'GREEN' || normalizedState === 'YELLOW') {
        soundEffects.playPhaseChange();
      }
      prevStateRef.current = normalizedState;
    }
  }, [normalizedState, isEmergencyMode]);

  const badgeVariant = isEmergencyMode
    ? 'danger'
    : normalizedState === 'GREEN'
    ? 'success'
    : normalizedState === 'YELLOW'
    ? 'warning'
    : 'neutral';

  const statusLabel = isEmergencyMode
    ? 'EMERGENCY PREEMPTION'
    : normalizedState === 'YELLOW'
    ? 'YELLOW CLEARANCE'
    : normalizedState === 'GREEN'
    ? 'ACTIVE GREEN'
    : 'HOLDING RED';

  return (
    <div
      className={`bg-[#11161D] p-4 rounded-xl border flex items-center justify-between gap-4 transition-colors ${
        isEmergencyMode ? 'border-[#EF4444]/60' : 'border-[#273242]'
      }`}
    >
      <div className="space-y-2 min-w-0 flex-1">
        <div className="flex flex-wrap items-center gap-2">
          <span className="font-mono text-sm font-semibold text-[#F3F4F6]">
            {signal_id}
          </span>
          <span className="text-sm font-medium text-[#60A5FA]">{direction}</span>
          {phase_id !== undefined && (
            <span className="text-xs font-mono text-[#9CA3AF] bg-[#171E28] px-2 py-0.5 rounded border border-[#273242]">
              Phase {phase_id}
            </span>
          )}
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <StatusBadge variant={badgeVariant} dot>
            {isEmergencyMode && <Siren className="w-3.5 h-3.5 mr-0.5" />}
            {statusLabel}
          </StatusBadge>
          {adaptive_action && adaptive_action !== 'NOMINAL' && (
            <StatusBadge variant="info">{adaptive_action}</StatusBadge>
          )}
        </div>

        {adaptive_reason && (
          <p className="text-xs text-[#9CA3AF] truncate" title={adaptive_reason}>
            {adaptive_reason}
          </p>
        )}
      </div>

      <div className="flex items-center gap-3.5 shrink-0">
        {/* 3-Aspect Traffic Signal Housing */}
        <div className="bg-[#0B0F14] p-1.5 rounded-lg border border-[#273242] flex flex-col items-center gap-1.5">
          <div
            className={`w-3.5 h-3.5 rounded-full transition-opacity ${
              normalizedState === 'RED' ? 'bg-[#EF4444]' : 'bg-[#EF4444]/20'
            }`}
          />
          <div
            className={`w-3.5 h-3.5 rounded-full transition-opacity ${
              normalizedState === 'YELLOW' ? 'bg-[#F59E0B]' : 'bg-[#F59E0B]/20'
            }`}
          />
          <div
            className={`w-3.5 h-3.5 rounded-full transition-opacity ${
              normalizedState === 'GREEN' ? 'bg-[#22C55E]' : 'bg-[#22C55E]/20'
            }`}
          />
        </div>

        <CircularSignalTimer
          remaining={displayRemaining}
          total={max_timer}
          state={normalizedState}
          size={54}
        />
      </div>
    </div>
  );
}
