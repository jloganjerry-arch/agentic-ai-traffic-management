import React, { useState, useEffect } from 'react';
import {
  TrafficCone,
  Sliders,
  ShieldAlert,
  RotateCcw,
  CheckCircle2,
  Clock,
  History,
} from 'lucide-react';
import { useSignalStatus } from '../api/queries/useSignalStatus';
import { useTrafficOverview } from '../api/queries/useTrafficOverview';
import { useGlideSetup } from '../api/queries/useGlideSetup';
import { useSignalsTelemetry } from '../hooks/useSignalsWebSocket';
import { useSignalHistory } from '../hooks/useSignalHistory';
import { SignalLight } from '../components/signals/SignalLight';
import { SectionCard } from '../components/layout/SectionCard';
import { StatusBadge } from '../components/layout/StatusBadge';
import { soundEffects } from '../theme/soundEffects';

export function SignalControlPage() {
  const { data: initialResponse } = useSignalStatus();
  const { data: overview } = useTrafficOverview();
  const {
    data: glideData,
    updateGlide,
    setSignalMode,
    manualOverride,
  } = useGlideSetup();

  const initialSignals = initialResponse?.signals || [];
  const { signals, meta, wsStatus, isStale } = useSignalsTelemetry(initialSignals);
  const transitionHistory = useSignalHistory();

  const activeMode = overview?.signal_mode || meta.signalMode || 'paired_corridor';
  const isOneByOne = activeMode === 'one_by_one';

  const [glideEnabled, setGlideEnabled] = useState(true);
  const [platoonExtension, setPlatoonExtension] = useState(4);
  const [gapOutThreshold, setGapOutThreshold] = useState(2.5);
  const [approachDurations, setApproachDurations] = useState({
    North: 35,
    East: 25,
    South: 30,
    West: 25,
  });
  const [pairedDurations, setPairedDurations] = useState({
    ns_green: 45,
    ew_green: 30,
  });
  const [feedback, setFeedback] = useState('');

  useEffect(() => {
    if (glideData) {
      if (glideData.glide_enabled !== undefined) setGlideEnabled(glideData.glide_enabled);
      if (glideData.platoon_extension_s !== undefined) setPlatoonExtension(glideData.platoon_extension_s);
      if (glideData.gap_out_threshold_s !== undefined) setGapOutThreshold(glideData.gap_out_threshold_s);
      if (glideData.active_approach_durations) setApproachDurations(glideData.active_approach_durations);
      if (glideData.ns_green_s !== undefined || glideData.ew_green_s !== undefined) {
        setPairedDurations({
          ns_green: glideData.ns_green_s ?? 45,
          ew_green: glideData.ew_green_s ?? 30,
        });
      }
    }
  }, [glideData]);

  const primarySignal = signals.find((s) => s.state === 'GREEN' || s.state === 'YELLOW') || signals[0];
  const remainingSec = primarySignal?.remaining_time ?? primarySignal?.timer_remaining ?? meta.remainingTime;
  const phaseStart = primarySignal?.phase_start_time;
  const phaseEnd = primarySignal?.phase_end_time;
  const phaseDuration =
    phaseEnd !== undefined && phaseStart !== undefined && phaseEnd > phaseStart
      ? Math.round(phaseEnd - phaseStart)
      : null;

  const currentPhaseLabel = overview?.current_signal_phase || '—';
  const isAllRed = signals.length > 0 && signals.every((s) => (s.state || '').toUpperCase() === 'RED');
  const isYellow = signals.some((s) => (s.state || '').toUpperCase() === 'YELLOW') || currentPhaseLabel.includes('YELLOW');
  const isWeatherClearance = overview?.active_scenario === 'weather_hazard';

  const handleToggleGlide = () => {
    const nextVal = !glideEnabled;
    setGlideEnabled(nextVal);
    updateGlide.mutate({
      enabled: nextVal,
      glide_enabled: nextVal,
      platoon_extension_s: platoonExtension,
      gap_out_threshold_s: gapOutThreshold,
      ns_green_s: pairedDurations.ns_green,
      ew_green_s: pairedDurations.ew_green,
      durations: approachDurations,
    });
  };

  const handleSaveGlide = () => {
    soundEffects.playClick();
    updateGlide.mutate(
      {
        enabled: glideEnabled,
        glide_enabled: glideEnabled,
        platoon_extension_s: platoonExtension,
        gap_out_threshold_s: gapOutThreshold,
        ns_green_s: pairedDurations.ns_green,
        ew_green_s: pairedDurations.ew_green,
        durations: approachDurations,
      },
      {
        onSuccess: () => {
          setFeedback('GLIDE timing parameters synchronized with backend.');
          setTimeout(() => setFeedback(''), 3500);
        },
      }
    );
  };

  const handleOverride = (action) => {
    soundEffects.playClick();
    manualOverride.mutate({ action, duration: 60 });
  };

  return (
    <div className="space-y-6">
      <SectionCard
        title="Authoritative Signal Timing & Clearance Status"
        subtitle="Values synchronized directly from backend /ws/signals telemetry (no frontend timer drift)"
        icon={Clock}
        action={
          <div className="flex items-center gap-2">
            <StatusBadge variant={isStale ? 'warning' : 'success'} dot>
              WS {wsStatus}
            </StatusBadge>
            {meta.decisionId && <StatusBadge variant="info">{meta.decisionId}</StatusBadge>}
          </div>
        }
      >
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3.5">
          <div className="bg-[#11161D] border border-[#273242] rounded-lg p-3.5">
            <span className="text-xs text-[#9CA3AF] block">Current Signal Phase</span>
            <span className="text-lg font-mono font-semibold text-[#F3F4F6] mt-1 block">
              {isAllRed ? 'ALL-RED CLEARANCE' : currentPhaseLabel}
            </span>
          </div>

          <div className="bg-[#11161D] border border-[#273242] rounded-lg p-3.5">
            <span className="text-xs text-[#9CA3AF] block">Allocated Phase Duration</span>
            <span className="text-lg font-mono font-semibold text-[#F3F4F6] mt-1 block">
              {phaseDuration !== null
                ? `${phaseDuration}s`
                : isOneByOne
                ? `${glideData?.active_approach_durations?.[glideData?.active_approach] ?? '—'}s`
                : `${currentPhaseLabel.includes('NS') ? glideData?.ns_green_s ?? '—' : glideData?.ew_green_s ?? '—'}s`}
            </span>
          </div>

          <div className="bg-[#11161D] border border-[#273242] rounded-lg p-3.5">
            <span className="text-xs text-[#9CA3AF] block">Backend Remaining Time</span>
            <span
              className={`text-lg font-mono font-semibold mt-1 block ${
                isYellow ? 'text-[#F59E0B]' : isAllRed ? 'text-[#EF4444]' : 'text-[#22C55E]'
              }`}
            >
              {remainingSec !== undefined && remainingSec !== null ? `${remainingSec}s` : '—'}
            </span>
          </div>

          <div className="bg-[#11161D] border border-[#273242] rounded-lg p-3.5">
            <span className="text-xs text-[#9CA3AF] block">Yellow Clearance</span>
            <div className="flex items-center gap-2 mt-1">
              <span className="text-lg font-mono font-semibold text-[#F59E0B]">
                {isWeatherClearance ? '5.0s' : '3.0s'}
              </span>
              {isYellow && <StatusBadge variant="warning">ACTIVE</StatusBadge>}
            </div>
          </div>

          <div className="bg-[#11161D] border border-[#273242] rounded-lg p-3.5">
            <span className="text-xs text-[#9CA3AF] block">All-Red Clearance</span>
            <div className="flex items-center gap-2 mt-1">
              <span className="text-lg font-mono font-semibold text-[#F3F4F6]">
                1.0s – 2.0s
              </span>
              {isAllRed && <StatusBadge variant="danger">ACTIVE</StatusBadge>}
            </div>
          </div>
        </div>

        {overview?.adaptive_event && (
          <div className="mt-3.5 p-3.5 rounded-lg bg-[#11161D] border border-[#273242] text-sm flex flex-wrap items-center justify-between gap-2">
            <div>
              <span className="text-[#9CA3AF] mr-2">Adaptive Timing Decision:</span>
              <span className="text-[#F3F4F6] font-medium">{overview.adaptive_event}</span>
            </div>
            <StatusBadge variant="info">{overview.adaptive_status || 'ADAPTIVE'}</StatusBadge>
          </div>
        )}
      </SectionCard>

      <SectionCard
        title="Signal Heads (N / S / E / W)"
        subtitle="Live aspect state, phase ID, and backend remaining seconds"
        icon={TrafficCone}
      >
        {signals.length === 0 ? (
          <div className="text-sm text-[#9CA3AF] py-6 text-center">
            Waiting for live signal states from `/api/v1/signals` and `/ws/signals`...
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {signals.map((sig, idx) => (
              <SignalLight key={sig.signal_id || idx} {...sig} />
            ))}
          </div>
        )}
      </SectionCard>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <SectionCard
          title="Signal Phasing & Adaptive GLIDE Configuration"
          subtitle="Switch between 2-Phase Paired and 4-Phase Isolated sequencing or tune GLIDE splits"
          icon={Sliders}
          className="lg:col-span-8"
          action={
            <button
              type="button"
              onClick={handleToggleGlide}
              className={`px-3.5 py-1.5 rounded-lg text-sm font-medium border transition-colors ${
                glideEnabled
                  ? 'bg-[#22C55E]/10 text-[#22C55E] border-[#22C55E]/30'
                  : 'bg-[#11161D] text-[#9CA3AF] border-[#273242]'
              }`}
            >
              {glideEnabled ? 'Adaptive GLIDE: Enabled' : 'Fixed Schedule (30s)'}
            </button>
          }
        >
          <div className="space-y-4">
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5">
              <button
                type="button"
                onClick={() => {
                  soundEffects.playClick();
                  setSignalMode.mutate('paired_corridor');
                }}
                disabled={setSignalMode.isPending}
                className={`p-4 rounded-lg border text-left transition-colors ${
                  !isOneByOne
                    ? 'bg-[#3B82F6]/12 border-[#3B82F6]/40 text-[#F3F4F6]'
                    : 'bg-[#11161D] border-[#273242] text-[#9CA3AF] hover:text-[#F3F4F6]'
                }`}
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="text-sm font-semibold">Paired Corridors (2-Phase)</span>
                  <span className="text-xs font-mono text-[#6B7280]">N+S ⇄ E+W</span>
                </div>
                <p className="text-xs text-[#9CA3AF] mt-1.5">
                  Simultaneous opposing arterial flow for maximum straight-through capacity.
                </p>
              </button>

              <button
                type="button"
                onClick={() => {
                  soundEffects.playClick();
                  setSignalMode.mutate('one_by_one');
                }}
                disabled={setSignalMode.isPending}
                className={`p-4 rounded-lg border text-left transition-colors ${
                  isOneByOne
                    ? 'bg-[#3B82F6]/12 border-[#3B82F6]/40 text-[#F3F4F6]'
                    : 'bg-[#11161D] border-[#273242] text-[#9CA3AF] hover:text-[#F3F4F6]'
                }`}
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="text-sm font-semibold">One-by-One (4-Phase Isolated)</span>
                  <span className="text-xs font-mono text-[#6B7280]">N → E → S → W</span>
                </div>
                <p className="text-xs text-[#9CA3AF] mt-1.5">
                  Conflict-free single-approach phases supporting protected turning movements.
                </p>
              </button>
            </div>

            {isOneByOne ? (
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
                {['North', 'East', 'South', 'West'].map((dir) => (
                  <div
                    key={dir}
                    className="bg-[#11161D] border border-[#273242] rounded-lg p-3.5 space-y-2"
                  >
                    <div className="flex items-center justify-between text-sm">
                      <span className="text-[#9CA3AF]">{dir}</span>
                      <span className="font-mono font-semibold text-[#F3F4F6]">
                        {approachDurations[dir] ?? 30}s
                      </span>
                    </div>
                    <input
                      type="range"
                      min="15"
                      max="65"
                      value={approachDurations[dir] ?? 30}
                      onChange={(e) =>
                        setApproachDurations((p) => ({ ...p, [dir]: Number(e.target.value) }))
                      }
                      className="w-full accent-[#3B82F6] cursor-pointer"
                    />
                  </div>
                ))}
              </div>
            ) : (
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5">
                <div className="bg-[#11161D] border border-[#273242] rounded-lg p-3.5 space-y-2">
                  <div className="flex items-center justify-between text-sm">
                    <span className="text-[#9CA3AF]">North-South Green</span>
                    <span className="font-mono font-semibold text-[#F3F4F6]">
                      {pairedDurations.ns_green}s
                    </span>
                  </div>
                  <input
                    type="range"
                    min="20"
                    max="80"
                    value={pairedDurations.ns_green}
                    onChange={(e) =>
                      setPairedDurations((p) => ({ ...p, ns_green: Number(e.target.value) }))
                    }
                    className="w-full accent-[#3B82F6] cursor-pointer"
                  />
                </div>
                <div className="bg-[#11161D] border border-[#273242] rounded-lg p-3.5 space-y-2">
                  <div className="flex items-center justify-between text-sm">
                    <span className="text-[#9CA3AF]">East-West Green</span>
                    <span className="font-mono font-semibold text-[#F3F4F6]">
                      {pairedDurations.ew_green}s
                    </span>
                  </div>
                  <input
                    type="range"
                    min="20"
                    max="80"
                    value={pairedDurations.ew_green}
                    onChange={(e) =>
                      setPairedDurations((p) => ({ ...p, ew_green: Number(e.target.value) }))
                    }
                    className="w-full accent-[#3B82F6] cursor-pointer"
                  />
                </div>
              </div>
            )}

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5">
              <div className="bg-[#11161D] border border-[#273242] rounded-lg p-3.5 flex items-center justify-between text-sm">
                <div>
                  <span className="text-[#F3F4F6] font-medium block">Platoon Extension</span>
                  <span className="text-xs text-[#6B7280]">Seconds added per platoon</span>
                </div>
                <select
                  value={platoonExtension}
                  onChange={(e) => setPlatoonExtension(Number(e.target.value))}
                  className="bg-[#171E28] border border-[#273242] rounded-md px-3 py-1.5 text-sm font-mono text-[#F3F4F6] focus:outline-none focus:border-[#3B82F6]"
                >
                  <option value={2}>+2s</option>
                  <option value={4}>+4s</option>
                  <option value={6}>+6s</option>
                  <option value={8}>+8s</option>
                </select>
              </div>

              <div className="bg-[#11161D] border border-[#273242] rounded-lg p-3.5 flex items-center justify-between text-sm">
                <div>
                  <span className="text-[#F3F4F6] font-medium block">Gap-Out Threshold</span>
                  <span className="text-xs text-[#6B7280]">Headway gap for early yield</span>
                </div>
                <select
                  value={gapOutThreshold}
                  onChange={(e) => setGapOutThreshold(Number(e.target.value))}
                  className="bg-[#171E28] border border-[#273242] rounded-md px-3 py-1.5 text-sm font-mono text-[#F3F4F6] focus:outline-none focus:border-[#3B82F6]"
                >
                  <option value={1.8}>1.8s</option>
                  <option value={2.5}>2.5s</option>
                  <option value={3.5}>3.5s</option>
                </select>
              </div>
            </div>

            <div className="flex flex-wrap items-center justify-between gap-3 pt-1">
              <button
                type="button"
                onClick={handleSaveGlide}
                disabled={updateGlide.isPending}
                className="px-4 py-2 rounded-lg bg-[#3B82F6] hover:bg-[#2563EB] text-white text-sm font-medium flex items-center gap-2 transition-colors disabled:opacity-50"
              >
                <CheckCircle2 className="w-4 h-4" />
                <span>{updateGlide.isPending ? 'Applying...' : 'Apply GLIDE Timing'}</span>
              </button>
              {feedback && (
                <span className="text-sm text-[#22C55E] font-medium">{feedback}</span>
              )}
            </div>
          </div>
        </SectionCard>

        <SectionCard
          title="Manual Signal Intervention"
          subtitle="Field officer override commands (60s hold)"
          icon={ShieldAlert}
          className="lg:col-span-4"
        >
          <div className="grid grid-cols-1 gap-3">
            <button
              type="button"
              onClick={() => handleOverride('HOLD_NS')}
              disabled={manualOverride.isPending}
              className="p-3.5 rounded-lg bg-[#11161D] hover:bg-[#1E2734] border border-[#273242] text-left transition-colors"
            >
              <span className="text-sm font-mono font-semibold text-[#60A5FA] block">
                HOLD_NS (Green N-S)
              </span>
              <span className="text-xs text-[#9CA3AF]">
                Flush North-South corridor, hold East-West Red
              </span>
            </button>

            <button
              type="button"
              onClick={() => handleOverride('HOLD_EW')}
              disabled={manualOverride.isPending}
              className="p-3.5 rounded-lg bg-[#11161D] hover:bg-[#1E2734] border border-[#273242] text-left transition-colors"
            >
              <span className="text-sm font-mono font-semibold text-[#22C55E] block">
                HOLD_EW (Green E-W)
              </span>
              <span className="text-xs text-[#9CA3AF]">
                Flush East-West corridor, hold North-South Red
              </span>
            </button>

            <button
              type="button"
              onClick={() => handleOverride('ALL_RED')}
              disabled={manualOverride.isPending}
              className="p-3.5 rounded-lg bg-[#EF4444]/10 hover:bg-[#EF4444]/15 border border-[#EF4444]/30 text-left transition-colors"
            >
              <span className="text-sm font-mono font-semibold text-[#EF4444] block">
                ALL_RED (Emergency Halt)
              </span>
              <span className="text-xs text-[#9CA3AF]">
                Force all 4 approaches to solid Red clearance
              </span>
            </button>

            <button
              type="button"
              onClick={() => handleOverride('RESUME_AUTO')}
              disabled={manualOverride.isPending}
              className="p-3.5 rounded-lg bg-[#22C55E]/10 hover:bg-[#22C55E]/15 border border-[#22C55E]/30 text-left transition-colors flex items-center justify-between"
            >
              <div>
                <span className="text-sm font-mono font-semibold text-[#22C55E] block">
                  RESUME_AUTO
                </span>
                <span className="text-xs text-[#9CA3AF]">
                  Return control to AI adaptive pipeline
                </span>
              </div>
              <RotateCcw className="w-4 h-4 text-[#22C55E]" />
            </button>
          </div>
        </SectionCard>
      </div>

      <SectionCard
        title="Signal Transition History"
        subtitle="Live phase changes recorded directly from /ws/signals frames"
        icon={History}
      >
        {transitionHistory.length === 0 ? (
          <div className="text-sm text-[#9CA3AF] py-4 text-center">
            Observing signal phase transitions... Changes will appear here as phases cycle.
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm font-mono">
              <thead className="text-[#9CA3AF] border-b border-[#273242]">
                <tr>
                  <th className="py-2.5 pr-4 font-medium">Time</th>
                  <th className="py-2.5 pr-4 font-medium">Sim Time</th>
                  <th className="py-2.5 pr-4 font-medium">Transition</th>
                  <th className="py-2.5 pr-4 font-medium">Decision ID</th>
                  <th className="py-2.5 pr-4 font-medium">Action</th>
                  <th className="py-2.5 font-medium">Phase Timer</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#273242]">
                {transitionHistory.slice(0, 15).map((item) => (
                  <tr key={item.id} className="hover:bg-[#1E2734]/40">
                    <td className="py-2.5 pr-4 text-[#9CA3AF]">{item.timestamp}</td>
                    <td className="py-2.5 pr-4 text-[#F3F4F6]">
                      {item.simulationTime !== null ? `${Number(item.simulationTime).toFixed(1)}s` : '—'}
                    </td>
                    <td className="py-2.5 pr-4 text-[#F3F4F6]">
                      {item.fromPhase} → <span className="text-[#60A5FA]">{item.toPhase}</span>
                    </td>
                    <td className="py-2.5 pr-4 text-[#9CA3AF]">{item.decisionId}</td>
                    <td className="py-2.5 pr-4 text-[#9CA3AF]">{item.adaptiveAction}</td>
                    <td className="py-2.5 text-[#F3F4F6]">{item.remainingTime}s</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </SectionCard>
    </div>
  );
}
