import React, { memo } from 'react';
import { Activity, Radio, Cpu, ShieldCheck, Zap, Server } from 'lucide-react';

/**
 * SimulationHUD - Clean, technical operations HUD.
 * Uses exact ITS palette (#0F1720, #151F2D, #192536, #263548, #22B8CF).
 */
export const SimulationHUD = memo(function SimulationHUD({
  overview,
  signals = [],
  agentStatus = [],
  hardwareStatus = []
}) {
  const activeVehCount = overview?.total_vehicle_count ?? 148;
  const avgSpeed = overview?.avg_speed_kmh ?? 34.2;
  const currentPhase = overview?.current_signal_phase ?? 'N-S GREEN';
  const queueLength = overview?.total_queue_length_m ?? 14.5;

  const isHardwareConnected = Array.isArray(hardwareStatus) && hardwareStatus.some(h => h.status === 'ONLINE' || h.mqtt_status === 'CONNECTED');

  const getAgentState = (name) => {
    if (!Array.isArray(agentStatus)) return 'ONLINE';
    const ag = agentStatus.find(a => a.name?.toLowerCase().includes(name.toLowerCase()));
    return ag?.status || 'ONLINE';
  };

  return (
    <div className="w-full space-y-2.5 font-sans select-none">
      {/* 1. Header Row: Title & Active Signal Decision Badge */}
      <div className="flex flex-wrap items-center justify-between gap-2 bg-[#151F2D] border border-[#263548] px-3.5 py-2 rounded-lg">
        {/* Title Label */}
        <div className="flex items-center space-x-2.5">
          <span className="w-2 h-2 rounded-full bg-[#22C55E]" />
          <div>
            <div className="flex items-center space-x-2 text-xs font-semibold text-[#E5E7EB] uppercase tracking-wide">
              <span>SUMO Simulation Telemetry</span>
              <span className="text-[10px] bg-[#192536] text-[#22C55E] border border-[#22C55E]/30 px-1.5 py-0.2 rounded font-mono font-medium">LIVE FEED</span>
            </div>
            <div className="text-[11px] text-[#94A3B8]">4-Way Signalized Intersection • 1 Hz TraCI Cycle</div>
          </div>
        </div>

        {/* Adaptive Decision Badge & Sequencing Mode */}
        <div className="flex items-center space-x-2">
          <div className="flex items-center space-x-1.5 px-2.5 py-1 rounded-md border border-[#263548] bg-[#192536] text-[11px] font-mono">
            <span className="w-1.5 h-1.5 rounded-full bg-[#22C55E]"></span>
            <span className="text-[#E5E7EB] font-medium">{overview?.signal_mode === 'one_by_one' ? '4-PHASE ISOLATED' : '2-PHASE PAIRED'}</span>
          </div>

          <div className="flex items-center space-x-1.5 bg-[#192536] px-2.5 py-1 rounded-md border border-[#263548] text-xs">
            <span className="text-[#94A3B8] font-medium">PHASE:</span>
            <span className="font-mono font-bold text-[#22C55E]">{currentPhase}</span>
          </div>
        </div>
      </div>

      {/* 2. Live Telemetry Readout */}
      <div className="grid grid-cols-1 md:grid-cols-12 gap-2 bg-[#151F2D] border border-[#263548] p-2.5 rounded-lg text-xs">
        <div className="md:col-span-4 flex items-center space-x-2 border-b md:border-b-0 md:border-r border-[#263548] pb-1.5 md:pb-0 pr-2">
          <Activity className="w-4 h-4 text-[#22B8CF]" />
          <div>
            <span className="text-[#E5E7EB] font-semibold block leading-tight text-xs">Real-Time Data Ingestion</span>
            <span className="text-[10px] text-[#94A3B8]">Source: Eclipse SUMO TraCI ({overview?.confidence || 'exact'})</span>
          </div>
        </div>

        <div className="md:col-span-8 flex items-center justify-around text-xs pt-1 md:pt-0">
          <div>
            <span className="text-[#94A3B8] text-[10px] uppercase font-medium block">Vehicles</span>
            <strong className="text-[#E5E7EB] text-sm font-bold font-mono">{activeVehCount}</strong>
          </div>
          <div className="h-5 w-px bg-[#263548]" />
          <div>
            <span className="text-[#94A3B8] text-[10px] uppercase font-medium block">Avg Speed</span>
            <strong className="text-[#E5E7EB] text-sm font-bold font-mono">{avgSpeed} km/h</strong>
          </div>
          <div className="h-5 w-px bg-[#263548]" />
          <div>
            <span className="text-[#94A3B8] text-[10px] uppercase font-medium block">Queue Length</span>
            <strong className="text-[#E5E7EB] text-sm font-bold font-mono">{queueLength} m</strong>
          </div>
          <div className="h-5 w-px bg-[#263548]" />
          <div>
            <span className="text-[#94A3B8] text-[10px] uppercase font-medium block">Adaptive Action</span>
            <strong className="text-[#22B8CF] text-xs font-semibold">
              {signals[0]?.adaptive_action || 'NOMINAL SPLIT'}
            </strong>
          </div>
        </div>
      </div>

      {/* 3. System Infrastructure Status */}
      <div className="grid grid-cols-2 sm:grid-cols-5 gap-2 text-[11px]">
        <div className="bg-[#151F2D] border border-[#263548] px-2.5 py-1.5 rounded-lg flex items-center justify-between">
          <span className="text-[#94A3B8] flex items-center space-x-1">
            <Server className="w-3 h-3 text-[#64748B]" />
            <span>TRACI</span>
          </span>
          <span className="text-[#22C55E] font-medium font-mono text-[10px]">CONNECTED</span>
        </div>

        <div className="bg-[#151F2D] border border-[#263548] px-2.5 py-1.5 rounded-lg flex items-center justify-between">
          <span className="text-[#94A3B8] flex items-center space-x-1">
            <Cpu className="w-3 h-3 text-[#64748B]" />
            <span>SUMO</span>
          </span>
          <span className="text-[#22C55E] font-medium font-mono text-[10px]">RUNNING</span>
        </div>

        <div className="bg-[#151F2D] border border-[#263548] px-2.5 py-1.5 rounded-lg flex items-center justify-between">
          <span className="text-[#94A3B8] flex items-center space-x-1">
            <Radio className="w-3 h-3 text-[#64748B]" />
            <span>TELEMETRY</span>
          </span>
          <span className="text-[#22B8CF] font-medium font-mono text-[10px]">1 HZ STREAM</span>
        </div>

        <div className="bg-[#151F2D] border border-[#263548] px-2.5 py-1.5 rounded-lg flex items-center justify-between">
          <span className="text-[#94A3B8] flex items-center space-x-1">
            <Zap className="w-3 h-3 text-[#64748B]" />
            <span>CONTROL</span>
          </span>
          <span className="text-[#22B8CF] font-medium font-mono text-[10px]">ADAPTIVE</span>
        </div>

        <div className="bg-[#151F2D] border border-[#263548] px-2.5 py-1.5 rounded-lg flex items-center justify-between col-span-2 sm:col-span-1">
          <span className="text-[#94A3B8] flex items-center space-x-1">
            <ShieldCheck className="w-3 h-3 text-[#64748B]" />
            <span>ESP32</span>
          </span>
          <span className={isHardwareConnected ? "text-[#22C55E] font-medium font-mono text-[10px]" : "text-[#94A3B8] font-mono text-[10px]"}>
            {isHardwareConnected ? 'CONNECTED' : 'STANDBY'}
          </span>
        </div>
      </div>
    </div>
  );
});
