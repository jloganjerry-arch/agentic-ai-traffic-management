import React, { useState } from 'react';
import axios from 'axios';
import { useQueryClient } from '@tanstack/react-query';
import { useSignalStatus } from '../../api/queries/useSignalStatus';
import { useSignalsWebSocket } from '../../hooks/useSignalsWebSocket';
import { useScenarioStore } from '../../store/scenarioStore';
import { useEmergencyControl } from '../../api/queries/useEmergencyControl';
import { useTrafficOverview } from '../../api/queries/useTrafficOverview';
import {
  Siren,
  ShieldCheck,
  ShieldAlert,
  Zap,
  Radio,
  Compass,
  AlertTriangle,
  RotateCcw,
  Sliders,
  CheckCircle2,
  Lock,
  Unlock,
  Sparkles
} from 'lucide-react';

/**
 * OfficerTacticalConsole - Dedicated Police & Dispatch Action Station.
 * Directly flanks the live intersection canvas with:
 * 1. Rapid 1-Click Priority Emergency Corridor Dispatch & Preemption
 * 2. Police Manual Signal Intervention (Hold NS, Hold EW, All-Red Stop, Resume Auto)
 * 3. 4-Way Compact Signal Light Heads with live countdowns & state
 */
export function OfficerTacticalConsole() {
  const queryClient = useQueryClient();
  const { data: initialResponse } = useSignalStatus();
  const { data: overview, refetch: refetchOverview } = useTrafficOverview();
  const initialSignals = initialResponse?.signals || (Array.isArray(initialResponse) ? initialResponse : []);
  const signals = useSignalsWebSocket(initialSignals);

  const {
    emergencyActive,
    emergencyRoute,
    emergencyVehicleType,
    setEmergencyDispatch
  } = useScenarioStore();

  const { triggerEmergencyCorridor } = useEmergencyControl();
  const [selectedRoute, setSelectedRoute] = useState(emergencyRoute || 'North-South');
  const [manualActionPending, setManualActionPending] = useState('');

  const activePhase = overview?.current_signal_phase || 'NS GREEN';

  // Handle 1-Click Emergency Vehicle Preemption
  const handleEmergencyDispatch = (vType) => {
    const isSameActive = emergencyActive && emergencyVehicleType === vType;
    const nextActive = !isSameActive;

    setEmergencyDispatch(vType, selectedRoute, nextActive);
    triggerEmergencyCorridor.mutate(
      {
        active: nextActive,
        direction: selectedRoute,
        vehicle_type: vType,
      },
      {
        onSuccess: () => {
          refetchOverview();
          queryClient.invalidateQueries({ queryKey: ['signalStatus'] });
        },
      }
    );
  };

  // Handle Police Manual Signal Intervention
  const handleManualOverride = async (action) => {
    setManualActionPending(action);
    try {
      await axios.post('/api/signals/manual-override', {
        action: action,
        duration: 60,
      });
      if (action === 'RESUME_AUTO') {
        setEmergencyDispatch('ambulance', selectedRoute, false);
      }
      await queryClient.invalidateQueries({ queryKey: ['trafficOverview'] });
      await queryClient.invalidateQueries({ queryKey: ['signalStatus'] });
      await queryClient.invalidateQueries({ queryKey: ['aiDecision'] });
      refetchOverview();
    } catch (err) {
      console.warn('Manual override error:', err);
    } finally {
      setManualActionPending('');
    }
  };

  return (
    <div className="flex flex-col h-full space-y-3 font-mono select-none">
      
      {/* 1. EMERGENCY CORRIDOR PREEMPTION COMMAND */}
      <div className={`p-3.5 rounded-2xl border transition-all ${
        emergencyActive
          ? 'bg-gradient-to-b from-rose-950/80 via-rose-950/40 to-slate-950/90 border-rose-500/70 shadow-[0_0_20px_rgba(244,63,94,0.3)]'
          : 'bg-slate-900/80 border-slate-800/90 shadow-md'
      }`}>
        {/* Header */}
        <div className="flex items-center justify-between border-b border-slate-800/80 pb-2.5">
          <div className="flex items-center space-x-2">
            <div className={`p-1.5 rounded-xl ${
              emergencyActive
                ? 'bg-rose-500 text-white animate-bounce shadow-[0_0_12px_#f43f5e]'
                : 'bg-rose-500/15 text-rose-400 border border-rose-500/30'
            }`}>
              <Siren className="w-4 h-4" />
            </div>
            <div>
              <h3 className="text-xs font-black tracking-wider uppercase text-rose-200">
                Emergency Green Corridor
              </h3>
              <p className="text-[10px] text-slate-400 font-sans">
                Instant priority preemption for first responders
              </p>
            </div>
          </div>
          <span className={`text-[9px] font-mono font-bold px-2 py-0.5 rounded-md border ${
            emergencyActive
              ? 'bg-rose-600 text-white border-rose-400 animate-pulse'
              : 'bg-slate-950 text-slate-400 border-slate-700'
          }`}>
            {emergencyActive ? '● LOCKED' : 'STANDBY'}
          </span>
        </div>

        {/* Route Selector & Dispatch Grid */}
        <div className="mt-2.5 space-y-2">
          {/* Target Route Selector */}
          <div className="flex items-center justify-between text-[10.5px]">
            <span className="text-slate-400 font-semibold flex items-center space-x-1">
              <Compass className="w-3.5 h-3.5 text-cyan-400" />
              <span>Target Wave:</span>
            </span>
            <div className="flex items-center space-x-1 bg-slate-950 p-0.5 rounded-lg border border-slate-800">
              {['North-South', 'East-West'].map((route) => (
                <button
                  key={route}
                  type="button"
                  onClick={() => {
                    setSelectedRoute(route);
                    if (emergencyActive) {
                      handleEmergencyDispatch(emergencyVehicleType || 'ambulance');
                    }
                  }}
                  className={`px-2 py-0.5 rounded text-[10px] font-bold transition cursor-pointer ${
                    selectedRoute === route
                      ? 'bg-cyan-500/20 text-cyan-300 border border-cyan-500/40 shadow-sm'
                      : 'text-slate-400 hover:text-slate-200'
                  }`}
                >
                  {route}
                </button>
              ))}
            </div>
          </div>

          {/* 3 Large Touch Target Buttons for Emergency Vehicles */}
          <div className="grid grid-cols-3 gap-1.5 pt-0.5">
            {[
              { id: 'ambulance', emoji: '🚑', label: 'Ambulance', border: 'border-rose-500/40' },
              { id: 'fire', emoji: '🚒', label: 'Fire Truck', border: 'border-red-500/40' },
              { id: 'police', emoji: '🚓', label: 'Police', border: 'border-blue-500/40' },
            ].map((v) => {
              const isActive = emergencyActive && emergencyVehicleType === v.id;
              return (
                <button
                  key={v.id}
                  type="button"
                  onClick={() => handleEmergencyDispatch(v.id)}
                  className={`py-2 px-1 rounded-xl text-center transition-all flex flex-col items-center justify-center space-y-1 cursor-pointer border ${
                    isActive
                      ? 'bg-gradient-to-b from-rose-600 to-red-700 text-white font-black border-rose-300 shadow-[0_0_15px_rgba(244,63,94,0.6)] animate-pulse'
                      : 'bg-slate-950/80 hover:bg-slate-800/90 text-slate-300 border-slate-800 hover:border-slate-700 active:scale-95'
                  }`}
                >
                  <span className="text-base">{v.emoji}</span>
                  <span className="text-[10px] font-bold leading-tight truncate w-full">{v.label}</span>
                </button>
              );
            })}
          </div>

          {/* Active Corridor Feedback / Disengage Fail-safe */}
          {emergencyActive ? (
            <div className="space-y-1.5 pt-1">
              <div className="bg-rose-950/80 border border-rose-500/50 rounded-xl p-2 text-[10.5px] text-rose-200 leading-tight">
                <div className="flex items-center space-x-1.5 font-bold">
                  <Lock className="w-3.5 h-3.5 text-rose-400" />
                  <span>PREEMPTION ACTIVE: {selectedRoute.toUpperCase()}</span>
                </div>
                <div className="text-[9.5px] text-rose-300/80 mt-0.5">
                  Holding Green on {selectedRoute} • Cross-streets solid RED
                </div>
              </div>
              <button
                type="button"
                onClick={() => handleEmergencyDispatch(emergencyVehicleType)}
                className="w-full py-2 bg-gradient-to-r from-slate-800 to-slate-900 hover:from-slate-700 hover:to-slate-800 text-slate-100 rounded-xl text-[11px] font-bold border border-slate-700 hover:border-emerald-500/40 flex items-center justify-center space-x-1.5 transition cursor-pointer active:scale-95"
              >
                <Unlock className="w-3.5 h-3.5 text-emerald-400" />
                <span>DISENGAGE PREEMPTION (RESUME FLOW)</span>
              </button>
            </div>
          ) : (
            <div className="text-[10px] text-slate-400 pt-0.5 text-center">
              Click 🚑, 🚒, or 🚓 to lock instant green corridor
            </div>
          )}
        </div>
      </div>

      {/* 2. POLICE MANUAL SIGNAL INTERVENTION STATION */}
      <div className="p-3.5 rounded-2xl border border-slate-800/90 bg-slate-900/80 shadow-md space-y-2.5">
        <div className="flex items-center justify-between border-b border-slate-800 pb-2">
          <div className="flex items-center space-x-2">
            <div className="p-1.5 rounded-xl bg-amber-500/15 border border-amber-500/30 text-amber-400">
              <ShieldAlert className="w-4 h-4" />
            </div>
            <div>
              <h3 className="text-xs font-black tracking-wider uppercase text-slate-200">
                Manual Signal Override
              </h3>
              <p className="text-[10px] text-slate-400 font-sans">
                Field officer override controls
              </p>
            </div>
          </div>
          <span className="text-[9px] font-mono px-2 py-0.5 rounded bg-slate-950 border border-slate-800 text-slate-400">
            FAIL-SAFE PROTECTED
          </span>
        </div>

        {/* 4 Action Buttons for Police Override */}
        <div className="grid grid-cols-2 gap-1.5">
          <button
            type="button"
            onClick={() => handleManualOverride('HOLD_NS')}
            disabled={manualActionPending !== ''}
            className="p-2 bg-slate-950 hover:bg-slate-800 border border-cyan-500/30 hover:border-cyan-400 text-cyan-200 rounded-xl text-[10.5px] font-bold text-left transition flex flex-col justify-between cursor-pointer active:scale-95"
            title="Force North-South corridor into continuous GREEN"
          >
            <span className="text-cyan-400 text-[10px] font-mono font-bold">HOLD NS GREEN</span>
            <span className="text-[9px] text-slate-400 mt-0.5">Flush North & South</span>
          </button>

          <button
            type="button"
            onClick={() => handleManualOverride('HOLD_EW')}
            disabled={manualActionPending !== ''}
            className="p-2 bg-slate-950 hover:bg-slate-800 border border-emerald-500/30 hover:border-emerald-400 text-emerald-200 rounded-xl text-[10.5px] font-bold text-left transition flex flex-col justify-between cursor-pointer active:scale-95"
            title="Force East-West corridor into continuous GREEN"
          >
            <span className="text-emerald-400 text-[10px] font-mono font-bold">HOLD EW GREEN</span>
            <span className="text-[9px] text-slate-400 mt-0.5">Flush East & West</span>
          </button>

          <button
            type="button"
            onClick={() => handleManualOverride('ALL_RED')}
            disabled={manualActionPending !== ''}
            className="p-2 bg-rose-950/40 hover:bg-rose-900/60 border border-rose-500/40 hover:border-rose-400 text-rose-200 rounded-xl text-[10.5px] font-bold text-left transition flex flex-col justify-between cursor-pointer active:scale-95"
            title="Force all directions into RED (Accident clearance / Safety halt)"
          >
            <span className="text-rose-400 text-[10px] font-mono font-bold flex items-center space-x-1">
              <AlertTriangle className="w-3 h-3 text-rose-400" />
              <span>ALL-RED STOP</span>
            </span>
            <span className="text-[9px] text-slate-400 mt-0.5">Accident Safety Hold</span>
          </button>

          <button
            type="button"
            onClick={() => handleManualOverride('RESUME_AUTO')}
            disabled={manualActionPending !== ''}
            className="p-2 bg-gradient-to-r from-emerald-950/80 to-teal-950/80 hover:from-emerald-900 hover:to-teal-900 border border-emerald-500/50 hover:border-emerald-400 text-emerald-200 rounded-xl text-[10.5px] font-bold text-left transition flex flex-col justify-between cursor-pointer active:scale-95"
            title="Resume AI Autonomous Adaptive GLIDE Timing"
          >
            <span className="text-emerald-400 text-[10px] font-mono font-bold flex items-center space-x-1">
              <RotateCcw className="w-3 h-3 text-emerald-400" />
              <span>RESUME AI AUTO</span>
            </span>
            <span className="text-[9px] text-slate-400 mt-0.5">Adaptive Optimization</span>
          </button>
        </div>
      </div>

      {/* 3. 4-WAY COMPACT SIGNAL HEADS MONITOR */}
      <div className="p-3.5 rounded-2xl border border-slate-800/90 bg-slate-900/80 shadow-md flex-1 flex flex-col justify-between space-y-2.5">
        <div className="flex items-center justify-between border-b border-slate-800 pb-2">
          <div className="flex items-center space-x-2">
            <Radio className="w-4 h-4 text-cyan-400 animate-pulse" />
            <h3 className="text-xs font-black tracking-wider uppercase text-slate-200">
              Live Signal Heads & Timers
            </h3>
          </div>
          <span className="text-[9px] font-mono text-emerald-400 bg-emerald-950/60 px-1.5 py-0.5 rounded border border-emerald-800">
            ● 1s TICK
          </span>
        </div>

        {/* 4 Directions in 2x2 Grid */}
        <div className="grid grid-cols-2 gap-2 flex-1">
          {['North', 'South', 'East', 'West'].map((dir) => {
            const sig = signals.find((s) => s.direction === dir) || {
              direction: dir,
              state: 'RED',
              timer_remaining: 15,
            };
            const isGreen = sig.state === 'GREEN';
            const isYellow = sig.state === 'YELLOW';
            const isRed = sig.state === 'RED';

            const countdown = sig.timer_remaining ?? sig.remaining_time ?? 15;

            return (
              <div
                key={dir}
                className={`p-2.5 rounded-xl border flex items-center justify-between transition-all ${
                  isGreen
                    ? 'bg-emerald-950/40 border-emerald-500/60 shadow-[0_0_12px_rgba(16,185,129,0.2)]'
                    : isYellow
                    ? 'bg-amber-950/40 border-amber-500/60 shadow-[0_0_12px_rgba(245,158,11,0.2)]'
                    : 'bg-slate-950/80 border-slate-800/90'
                }`}
              >
                <div>
                  <div className="text-[11px] font-bold text-slate-200 uppercase">
                    {dir}
                  </div>
                  <div className="text-[9px] text-slate-400 font-mono mt-0.5">
                    {isGreen ? 'FLOWING' : isYellow ? 'CLEARING' : 'HOLDING'}
                  </div>
                </div>

                {/* Light Beacon & Countdown */}
                <div className="flex items-center space-x-2">
                  <div className="text-right">
                    <span className={`text-base font-black font-mono leading-none block ${
                      isGreen ? 'text-emerald-400' : isYellow ? 'text-amber-400' : 'text-slate-400'
                    }`}>
                      {countdown}s
                    </span>
                    <span className="text-[8px] font-bold uppercase text-slate-500 block mt-0.5">
                      {sig.state}
                    </span>
                  </div>

                  {/* 3-Dot Mini Traffic Light Indicator */}
                  <div className="flex flex-col space-y-1 bg-slate-900 p-1 rounded-md border border-slate-800">
                    <span className={`w-2 h-2 rounded-full ${isRed ? 'bg-rose-500 shadow-[0_0_6px_#f43f5e]' : 'bg-slate-800'}`} />
                    <span className={`w-2 h-2 rounded-full ${isYellow ? 'bg-amber-400 shadow-[0_0_6px_#f59e0b] animate-ping' : 'bg-slate-800'}`} />
                    <span className={`w-2 h-2 rounded-full ${isGreen ? 'bg-emerald-400 shadow-[0_0_6px_#10b981] animate-pulse' : 'bg-slate-800'}`} />
                  </div>
                </div>
              </div>
            );
          })}
        </div>

        <div className="text-[10px] text-slate-400 pt-1 border-t border-slate-800/80 flex items-center justify-between">
          <span>Active Phase: <strong className="text-cyan-300">{activePhase}</strong></span>
          <span className="text-emerald-400 font-bold">Auto-Actuated</span>
        </div>
      </div>

    </div>
  );
}
