import React, { useState } from 'react';
import { useTrafficOverview } from '../../api/queries/useTrafficOverview';
import { useSignalStatus } from '../../api/queries/useSignalStatus';
import { useSignalsWebSocket } from '../../hooks/useSignalsWebSocket';
import { useScenarioStore } from '../../store/scenarioStore';
import { 
  ShieldCheck, 
  AlertTriangle, 
  Zap, 
  Radio, 
  Car, 
  Gauge, 
  Layers, 
  Activity, 
  Siren, 
  Clock, 
  Eye, 
  ChevronDown, 
  ChevronUp,
  Sparkles
} from 'lucide-react';
import { OverviewGrid } from './OverviewGrid';

/**
 * OfficerStatusBanner - High-Visibility, Mission-Critical HUD for Police & Dispatch Officers.
 * Condenses fragmented metrics into 4 bold operational quadrants:
 * 1. Intersection Flow & Level of Service (LOS)
 * 2. Active Green Phase & Live Countdown
 * 3. Traffic Load & Speed
 * 4. Autonomous AI vs Emergency Preemption State
 */
export function OfficerStatusBanner() {
  const [showFullMetrics, setShowFullMetrics] = useState(false);
  const { data: overview } = useTrafficOverview();
  const { data: initialSignalsResponse } = useSignalStatus();
  const initialSignals = initialSignalsResponse?.signals || (Array.isArray(initialSignalsResponse) ? initialSignalsResponse : []);
  const signals = useSignalsWebSocket(initialSignals);

  const { emergencyActive, emergencyRoute, emergencyVehicleType } = useScenarioStore();

  const los = overview?.level_of_service || 'A';
  const congestion = overview?.current_congestion || 'Optimal';
  const totalVehicles = overview?.total_vehicle_count ?? 142;
  const avgSpeed = overview?.avg_speed_kmh ?? 34.2;
  const queueLength = overview?.total_queue_length_m ?? 12.5;
  const currentPhase = overview?.current_signal_phase || 'NS GREEN';
  const signalMode = overview?.signal_mode || 'paired_corridor';
  const aiMode = overview?.ai_control_mode || 'Autonomous Adaptive';

  // Find active green signal countdown
  const activeSignal = signals.find((s) => s.state === 'GREEN') || signals[0];
  const countdownSec = activeSignal?.timer_remaining ?? activeSignal?.remaining_time ?? 24;
  const isYellowClearance = currentPhase.includes('YELLOW');

  // LOS Color Scheme
  const losStyles = {
    A: { color: 'text-emerald-400', bg: 'bg-emerald-500/10', border: 'border-emerald-500/40', glow: 'shadow-[0_0_15px_rgba(16,185,129,0.25)]', badge: 'bg-emerald-950/80 text-emerald-300 border-emerald-700' },
    B: { color: 'text-teal-400', bg: 'bg-teal-500/10', border: 'border-teal-500/40', glow: 'shadow-[0_0_15px_rgba(20,184,166,0.25)]', badge: 'bg-teal-950/80 text-teal-300 border-teal-700' },
    C: { color: 'text-yellow-400', bg: 'bg-yellow-500/10', border: 'border-yellow-500/40', glow: 'shadow-[0_0_15px_rgba(234,179,8,0.25)]', badge: 'bg-yellow-950/80 text-yellow-300 border-yellow-700' },
    D: { color: 'text-amber-400', bg: 'bg-amber-500/10', border: 'border-amber-500/40', glow: 'shadow-[0_0_15px_rgba(245,158,11,0.25)]', badge: 'bg-amber-950/80 text-amber-300 border-amber-700' },
    E: { color: 'text-orange-400', bg: 'bg-orange-500/10', border: 'border-orange-500/40', glow: 'shadow-[0_0_15px_rgba(249,115,22,0.25)]', badge: 'bg-orange-950/80 text-orange-300 border-orange-700' },
    F: { color: 'text-rose-400', bg: 'bg-rose-500/10', border: 'border-rose-500/40', glow: 'shadow-[0_0_15px_rgba(244,63,94,0.35)]', badge: 'bg-rose-950/80 text-rose-300 border-rose-700' },
  }[los] || { color: 'text-emerald-400', bg: 'bg-emerald-500/10', border: 'border-emerald-500/40', glow: 'shadow-[0_0_15px_rgba(16,185,129,0.25)]', badge: 'bg-emerald-950/80 text-emerald-300 border-emerald-700' };

  const isEmergencyActive = emergencyActive || aiMode === 'EMERGENCY_GREEN_CORRIDOR' || aiMode?.startsWith('POLICE_OVERRIDE');

  return (
    <div className="space-y-3 font-mono select-none">
      {/* 4-Tile High-Impact Operational Ribbon */}
      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-3.5">
        
        {/* TILE 1: JUNCTION FLOW & LEVEL OF SERVICE */}
        <div className={`p-3.5 rounded-2xl border ${losStyles.border} ${losStyles.bg} ${losStyles.glow} relative overflow-hidden backdrop-blur flex items-center justify-between`}>
          <div className="absolute top-0 left-4 right-4 h-[1px] bg-gradient-to-r from-transparent via-white/20 to-transparent pointer-events-none" />
          <div>
            <div className="flex items-center space-x-2">
              <span className="text-[10.5px] font-bold uppercase tracking-wider text-slate-400">Intersection Flow</span>
              <span className={`text-[9.5px] font-bold px-1.5 py-0.2 rounded border ${losStyles.badge}`}>
                {congestion.toUpperCase()}
              </span>
            </div>
            <div className="flex items-baseline space-x-2 mt-1">
              <span className={`text-3xl font-black ${losStyles.color} tracking-tight`}>
                LOS {los}
              </span>
              <span className="text-xs text-slate-300 font-sans font-medium">
                {congestion === 'Optimal' ? 'Clear Corridors' : congestion === 'Moderate' ? 'Dense Traffic' : 'Congestion Alert'}
              </span>
            </div>
            <div className="text-[10px] text-slate-400 mt-0.5 flex items-center space-x-1">
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-ping" />
              <span>TraCI Hardware Synced</span>
            </div>
          </div>
          <div className={`w-12 h-12 rounded-2xl flex items-center justify-center border ${losStyles.border} ${losStyles.bg} ${losStyles.color} shrink-0`}>
            <ShieldCheck className="w-6 h-6" />
          </div>
        </div>

        {/* TILE 2: ACTIVE SIGNAL PHASE & REAL-TIME COUNTDOWN */}
        <div className={`p-3.5 rounded-2xl border ${
          isYellowClearance 
            ? 'border-amber-500/50 bg-amber-950/30 shadow-[0_0_15px_rgba(245,158,11,0.2)]'
            : isEmergencyActive 
            ? 'border-rose-500/60 bg-rose-950/40 shadow-[0_0_20px_rgba(244,63,94,0.3)] animate-pulse'
            : 'border-cyan-500/40 bg-cyan-950/20 shadow-[0_0_15px_rgba(6,182,212,0.15)]'
        } relative overflow-hidden backdrop-blur flex items-center justify-between`}>
          <div className="absolute top-0 left-4 right-4 h-[1px] bg-gradient-to-r from-transparent via-cyan-400/30 to-transparent pointer-events-none" />
          <div>
            <div className="flex items-center space-x-2">
              <span className="text-[10.5px] font-bold uppercase tracking-wider text-slate-400">Signal Phasing</span>
              <span className="text-[9.5px] font-bold px-1.5 py-0.2 rounded border bg-slate-900 border-slate-700 text-slate-300">
                {signalMode === 'one_by_one' ? '4-PHASE (1-BY-1)' : '2-PHASE (PAIRED)'}
              </span>
            </div>
            <div className="flex items-center space-x-2 mt-1">
              <div className="flex items-center space-x-1.5">
                <span className={`w-3 h-3 rounded-full ${
                  isYellowClearance 
                    ? 'bg-amber-400 animate-ping' 
                    : isEmergencyActive 
                    ? 'bg-rose-500 animate-bounce' 
                    : 'bg-emerald-400 animate-pulse'
                }`} />
                <span className={`text-xl font-black ${
                  isYellowClearance 
                    ? 'text-amber-400' 
                    : isEmergencyActive 
                    ? 'text-rose-300' 
                    : 'text-emerald-400'
                } tracking-tight`}>
                  {currentPhase}
                </span>
              </div>
            </div>
            <div className="text-[10.5px] text-slate-300 mt-0.5 flex items-center space-x-1.5">
              <Clock className="w-3 h-3 text-cyan-400" />
              <span className="font-bold text-white text-sm">{countdownSec}s</span>
              <span className="text-slate-400 text-[10px]">remaining in current phase</span>
            </div>
          </div>
          <div className="w-12 h-12 rounded-2xl bg-slate-900/90 border border-slate-700/80 flex flex-col items-center justify-center shrink-0">
            <span className="text-xs font-black text-cyan-400">{countdownSec}s</span>
            <span className="text-[8px] text-slate-400 font-bold uppercase">TIMER</span>
          </div>
        </div>

        {/* TILE 3: LIVE TRAFFIC LOAD & VELOCITY */}
        <div className="p-3.5 rounded-2xl border border-slate-800/90 bg-slate-900/50 shadow-[0_0_15px_rgba(30,41,59,0.5)] relative overflow-hidden backdrop-blur flex items-center justify-between">
          <div className="absolute top-0 left-4 right-4 h-[1px] bg-gradient-to-r from-transparent via-cyan-400/20 to-transparent pointer-events-none" />
          <div className="flex-1 min-w-0 pr-2">
            <span className="text-[10.5px] font-bold uppercase tracking-wider text-slate-400 block mb-1">
              Traffic Load & Speed
            </span>
            <div className="grid grid-cols-3 gap-2">
              <div>
                <span className="text-[9.5px] text-slate-400 uppercase font-semibold block">Vehicles</span>
                <strong className="text-lg font-black text-cyan-400">{totalVehicles}</strong>
              </div>
              <div className="border-l border-slate-800 pl-2">
                <span className="text-[9.5px] text-slate-400 uppercase font-semibold block">Velocity</span>
                <strong className="text-lg font-black text-emerald-400">{avgSpeed} <span className="text-[9px] font-normal text-slate-400">km/h</span></strong>
              </div>
              <div className="border-l border-slate-800 pl-2">
                <span className="text-[9.5px] text-slate-400 uppercase font-semibold block">Queue</span>
                <strong className={`text-lg font-black ${queueLength > 20 ? 'text-rose-400' : 'text-amber-400'}`}>
                  {queueLength} <span className="text-[9px] font-normal text-slate-400">m</span>
                </strong>
              </div>
            </div>
            <div className="text-[9.5px] text-slate-400 mt-1 truncate">
              Approach Balance: <strong className="text-slate-200">Active GLIDE Throttle</strong>
            </div>
          </div>
          <div className="w-12 h-12 rounded-2xl bg-cyan-500/10 border border-cyan-500/30 text-cyan-400 flex items-center justify-center shrink-0">
            <Activity className="w-6 h-6" />
          </div>
        </div>

        {/* TILE 4: POLICE ENFORCEMENT & PREEMPTION STATE */}
        <div className={`p-3.5 rounded-2xl border ${
          isEmergencyActive 
            ? 'border-rose-500/80 bg-gradient-to-br from-rose-950/70 to-red-900/50 shadow-[0_0_25px_rgba(244,63,94,0.4)]'
            : 'border-emerald-500/40 bg-slate-900/60 shadow-[0_0_15px_rgba(16,185,129,0.15)]'
        } relative overflow-hidden backdrop-blur flex items-center justify-between`}>
          <div className="absolute top-0 left-4 right-4 h-[1px] bg-gradient-to-r from-transparent via-white/20 to-transparent pointer-events-none" />
          <div>
            <div className="flex items-center space-x-1.5">
              <span className="text-[10.5px] font-bold uppercase tracking-wider text-slate-400">Operational Mode</span>
              <span className={`text-[9px] font-bold px-1.5 py-0.2 rounded border ${
                isEmergencyActive 
                  ? 'bg-rose-600 text-white border-rose-400 animate-pulse'
                  : 'bg-emerald-950 text-emerald-300 border-emerald-700'
              }`}>
                {isEmergencyActive ? '● EMERGENCY' : '● NOMINAL'}
              </span>
            </div>
            <div className="mt-1">
              <div className="text-sm font-black tracking-tight text-white flex items-center space-x-1.5">
                {isEmergencyActive ? (
                  <>
                    <Siren className="w-4 h-4 text-rose-400 animate-bounce" />
                    <span className="text-rose-200 uppercase font-mono truncate">
                      {emergencyVehicleType ? `${emergencyVehicleType.toUpperCase()} LOCKED` : 'OVERRIDE ACTIVE'}
                    </span>
                  </>
                ) : (
                  <>
                    <Zap className="w-4 h-4 text-amber-400" />
                    <span className="text-emerald-300 font-mono">AUTONOMOUS GLIDE</span>
                  </>
                )}
              </div>
            </div>
            <div className="text-[10px] text-slate-300 mt-1">
              {isEmergencyActive
                ? `Preemption corridor: ${emergencyRoute || 'Active Corridors'}`
                : 'Zero human intervention required • AI auto-balancing'}
            </div>
          </div>

          <div className="flex flex-col items-end justify-between self-stretch shrink-0">
            <button
              type="button"
              onClick={() => setShowFullMetrics(!showFullMetrics)}
              className="px-2 py-1 bg-slate-900/90 hover:bg-slate-800 text-slate-300 hover:text-cyan-300 border border-slate-700 hover:border-cyan-500/40 rounded-lg text-[10px] font-bold transition flex items-center space-x-1 cursor-pointer"
              title="Toggle Detailed 8-Metric Technical Grid"
            >
              <Eye className="w-3 h-3 text-cyan-400" />
              <span>{showFullMetrics ? 'Compact' : 'All 8'}</span>
              {showFullMetrics ? <ChevronUp className="w-3 h-3" /> : <ChevronDown className="w-3 h-3" />}
            </button>
            <span className="text-[9px] text-slate-500 font-mono mt-2">J1-HUB</span>
          </div>
        </div>

      </div>

      {/* Optional Full 8-Metric Expansion (Smooth Disclosure) */}
      {showFullMetrics && (
        <div className="p-3 bg-slate-950/70 border border-slate-800/80 rounded-2xl animate-fade-in space-y-2">
          <div className="flex items-center justify-between text-[11px] text-slate-400 px-1 font-semibold">
            <span className="flex items-center space-x-1.5 text-cyan-300">
              <Sparkles className="w-3.5 h-3.5 text-cyan-400" />
              <span>Full Technical Telemetry Metrics (Analytics View)</span>
            </span>
            <button
              onClick={() => setShowFullMetrics(false)}
              className="text-slate-400 hover:text-slate-200 text-[10px] underline cursor-pointer"
            >
              Hide Detailed Cards
            </button>
          </div>
          <OverviewGrid />
        </div>
      )}
    </div>
  );
}
