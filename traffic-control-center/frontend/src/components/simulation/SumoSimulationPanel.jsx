import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { SectionCard } from '../layout/SectionCard';
import { IntersectionRenderer } from './IntersectionRenderer';
import { SimulationHUD } from './SimulationHUD';
import { VehicleDetailModal } from './VehicleDetailModal';
import { CorridorSyncMap } from './CorridorSyncMap';

import { useApproachData } from '../../api/queries/useApproachData';
import { useSignalStatus } from '../../api/queries/useSignalStatus';
import { useSignalsWebSocket } from '../../hooks/useSignalsWebSocket';
import { useTrafficOverview } from '../../api/queries/useTrafficOverview';
import { useAgentStatus } from '../../api/queries/useAgentStatus';
import { useHardwareStatus } from '../../api/queries/useHardwareStatus';
import { useScenarioStore } from '../../store/scenarioStore';
import { useEmergencyControl } from '../../api/queries/useEmergencyControl';
import { soundEffects } from '../../theme/soundEffects';

import { 
  MonitorPlay, 
  Play, 
  Pause, 
  RefreshCw, 
  FastForward, 
  Siren, 
  Waves,
  Sun,
  CloudRain,
  CloudFog,
  Moon
} from 'lucide-react';

/**
 * SumoSimulationPanel - Professional ITS Traffic Simulation Control Center.
 */
export function SumoSimulationPanel() {
  const [isPlaying, setIsPlaying] = useState(true);
  const [simSpeed, setSimSpeed] = useState(1);
  const [tick, setTick] = useState(0);
  const [selectedVehicle, setSelectedVehicle] = useState(null);
  const [viewMode, setViewMode] = useState('canvas'); // 'canvas' | 'corridor'
  const [weather, setWeather] = useState('clear'); // 'clear' | 'rain' | 'fog' | 'night'

  const { data: approachesResponse } = useApproachData();
  const approaches = approachesResponse?.approaches || (Array.isArray(approachesResponse) ? approachesResponse : []);
  const telemetryVehicles = React.useMemo(() => {
    if (approachesResponse?.vehicles && Array.isArray(approachesResponse.vehicles) && approachesResponse.vehicles.length > 0) {
      return approachesResponse.vehicles;
    }
    if (Array.isArray(approaches) && approaches.length > 0) {
      const extracted = [];
      approaches.forEach(app => {
        if (app.vehicles && Array.isArray(app.vehicles)) {
          extracted.push(...app.vehicles);
        }
      });
      return extracted;
    }
    return [];
  }, [approachesResponse, approaches]);

  const { data: initialSignalsResponse } = useSignalStatus();
  const initialSignals = initialSignalsResponse?.signals || (Array.isArray(initialSignalsResponse) ? initialSignalsResponse : []);
  const signals = useSignalsWebSocket(initialSignals);

  const { data: overview, refetch: refetchOverview } = useTrafficOverview();
  const { data: agentStatusResponse } = useAgentStatus();
  const agentStatus = agentStatusResponse?.agent_status || (Array.isArray(agentStatusResponse) ? agentStatusResponse : []);
  const { data: hardwareResponse } = useHardwareStatus();
  const hardwareStatus = hardwareResponse?.hardware_status || (Array.isArray(hardwareResponse) ? hardwareResponse : []);

  const { 
    activeScenario, 
    scenarioApproach, 
    emergencyVehicleType, 
    emergencyActive, 
    emergencyRoute, 
    signalMode, 
    setSignalMode, 
    setEmergencyDispatch, 
  } = useScenarioStore();

  const { triggerEmergencyCorridor } = useEmergencyControl();

  useEffect(() => {
    if (!isPlaying) return;
    const interval = setInterval(() => {
      setTick((t) => (t + 1) % 1000);
    }, 40 / simSpeed);
    return () => clearInterval(interval);
  }, [isPlaying, simSpeed]);

  const handleToggleSignalMode = async (newMode) => {
    soundEffects.playClick();
    setSignalMode(newMode);
    try {
      await axios.post('/api/signals/mode', { mode: newMode });
      refetchOverview();
    } catch (err) {
      console.warn('Backend signal mode update:', err);
    }
  };

  const handleQuickEmergencyDispatch = async (vType) => {
    const route = emergencyRoute || 'North-South';
    const nextActive = !emergencyActive || emergencyVehicleType !== vType;

    if (nextActive) {
      soundEffects.playEmergencySiren();
    } else {
      soundEffects.playClick();
    }

    setEmergencyDispatch(vType, route, nextActive);

    triggerEmergencyCorridor.mutate({
      active: nextActive,
      direction: route,
      vehicle_type: vType
    });
  };

  return (
    <SectionCard
      title="Live Intersection Telemetry & Simulation Feed"
      icon={MonitorPlay}
      action={
        <div className="flex flex-wrap items-center gap-2">
          {/* View Mode Toggle */}
          <div className="flex items-center bg-[#0F1720] p-1 rounded-lg border border-[#263548] text-xs font-mono">
            <button
              onClick={() => {
                soundEffects.playClick();
                setViewMode('canvas');
              }}
              className={`px-2 py-0.5 rounded text-[10px] font-medium transition-colors flex items-center space-x-1 ${
                viewMode === 'canvas'
                  ? 'bg-[#192536] text-[#22B8CF] border border-[#22B8CF]/40'
                  : 'text-[#94A3B8] hover:text-[#E5E7EB]'
              }`}
            >
              <MonitorPlay className="w-3 h-3" />
              <span>Intersection 2D</span>
            </button>
            <button
              onClick={() => {
                soundEffects.playClick();
                setViewMode('corridor');
              }}
              className={`px-2 py-0.5 rounded text-[10px] font-medium transition-colors flex items-center space-x-1 ml-1 ${
                viewMode === 'corridor'
                  ? 'bg-[#192536] text-[#22B8CF] border border-[#22B8CF]/40'
                  : 'text-[#94A3B8] hover:text-[#E5E7EB]'
              }`}
            >
              <Waves className="w-3 h-3" />
              <span>Corridor Wave</span>
            </button>
          </div>

          {/* Environmental Simulator Selector */}
          <div className="hidden sm:flex items-center bg-[#0F1720] px-1.5 py-1 rounded-lg border border-[#263548] text-[10px] font-mono space-x-1">
            <button
              onClick={() => { soundEffects.playClick(); setWeather('clear'); }}
              className={`p-1 rounded ${weather === 'clear' ? 'bg-[#192536] text-[#F59E0B]' : 'text-[#64748B] hover:text-[#94A3B8]'}`}
              title="Weather: Clear (Standard friction)"
            >
              <Sun className="w-3 h-3" />
            </button>
            <button
              onClick={() => { soundEffects.playClick(); setWeather('rain'); }}
              className={`p-1 rounded ${weather === 'rain' ? 'bg-[#192536] text-[#22B8CF]' : 'text-[#64748B] hover:text-[#94A3B8]'}`}
              title="Weather: Wet Surface"
            >
              <CloudRain className="w-3 h-3" />
            </button>
            <button
              onClick={() => { soundEffects.playClick(); setWeather('fog'); }}
              className={`p-1 rounded ${weather === 'fog' ? 'bg-[#192536] text-[#E5E7EB]' : 'text-[#64748B] hover:text-[#94A3B8]'}`}
              title="Weather: Low Visibility"
            >
              <CloudFog className="w-3 h-3" />
            </button>
            <button
              onClick={() => { soundEffects.playClick(); setWeather('night'); }}
              className={`p-1 rounded ${weather === 'night' ? 'bg-[#192536] text-[#94A3B8]' : 'text-[#64748B] hover:text-[#94A3B8]'}`}
              title="Weather: Night"
            >
              <Moon className="w-3 h-3" />
            </button>
          </div>

          {/* Signal Mode Toggle */}
          <div className="flex items-center bg-[#0F1720] px-1.5 py-1 rounded-lg border border-[#263548] text-xs font-mono">
            <span className="text-[#64748B] mr-2 text-[10px] hidden lg:inline">PHASING:</span>
            <button
              onClick={() => handleToggleSignalMode('one_by_one')}
              className={`px-2 py-0.5 rounded text-[10px] font-medium transition-colors ${
                (signalMode === 'one_by_one' || overview?.signal_mode === 'one_by_one')
                  ? 'bg-[#192536] text-[#22B8CF] border border-[#22B8CF]/40'
                  : 'text-[#94A3B8] hover:text-[#E5E7EB]'
              }`}
            >
              4-Phase
            </button>
            <button
              onClick={() => handleToggleSignalMode('paired_corridor')}
              className={`px-2 py-0.5 rounded text-[10px] font-medium transition-colors ml-1 ${
                (signalMode !== 'one_by_one' && overview?.signal_mode !== 'one_by_one')
                  ? 'bg-[#192536] text-[#22B8CF] border border-[#22B8CF]/40'
                  : 'text-[#94A3B8] hover:text-[#E5E7EB]'
              }`}
            >
              2-Phase
            </button>
          </div>

          {/* Speed & Playback Controls */}
          <div className="flex items-center space-x-1 bg-[#0F1720] px-2 py-1 rounded-lg border border-[#263548] text-xs font-mono">
            <button
              onClick={() => {
                soundEffects.playClick();
                setIsPlaying(!isPlaying);
              }}
              className="p-1 hover:bg-[#192536] rounded text-[#22B8CF] transition-colors"
              title={isPlaying ? 'Pause Simulation' : 'Resume Simulation'}
            >
              {isPlaying ? <Pause className="w-3.5 h-3.5" /> : <Play className="w-3.5 h-3.5" />}
            </button>
            <button
              onClick={() => {
                soundEffects.playClick();
                setSimSpeed((s) => (s === 1 ? 2 : s === 2 ? 5 : 1));
              }}
              className="px-2 py-0.5 rounded font-mono text-[10px] bg-[#192536] text-[#94A3B8] hover:text-[#E5E7EB] transition-colors flex items-center space-x-1"
            >
              <FastForward className="w-3 h-3 text-[#22B8CF]" />
              <span>{simSpeed}x</span>
            </button>
            <button
              onClick={() => {
                soundEffects.playClick();
                setTick(0);
                setIsPlaying(true);
              }}
              className="p-1 hover:bg-[#192536] rounded text-[#64748B] hover:text-[#E5E7EB] transition-colors"
              title="Reset Simulation Clock"
            >
              <RefreshCw className="w-3.5 h-3.5" />
            </button>
          </div>
        </div>
      }
    >
      <div className="space-y-3.5">
        {/* Quick Emergency Dispatch Bar */}
        <div className={`p-2.5 rounded-lg flex flex-wrap items-center justify-between gap-2 text-xs border transition-colors ${
          emergencyActive ? 'bg-[#241216] border-[#EF4444]' : 'bg-[#0F1720] border-[#263548]'
        }`}>
          <div className="flex items-center space-x-2">
            <Siren className={`w-4 h-4 ${emergencyActive ? 'text-[#EF4444]' : 'text-[#94A3B8]'}`} />
            <span className="text-[#E5E7EB] font-medium text-xs">Emergency Signal Preemption:</span>
          </div>

          <div className="flex items-center space-x-2">
            <button
              onClick={() => handleQuickEmergencyDispatch('ambulance')}
              className={`px-2.5 py-1 rounded-md text-xs font-medium transition-colors flex items-center space-x-1.5 border ${
                emergencyActive && emergencyVehicleType === 'ambulance'
                  ? 'bg-[#EF4444] text-white border-[#EF4444]'
                  : 'bg-[#151F2D] text-[#E5E7EB] hover:bg-[#192536] border-[#263548]'
              }`}
            >
              <span>🚑</span>
              <span>Ambulance Priority</span>
            </button>

            <button
              onClick={() => handleQuickEmergencyDispatch('fire')}
              className={`px-2.5 py-1 rounded-md text-xs font-medium transition-colors flex items-center space-x-1.5 border ${
                emergencyActive && emergencyVehicleType === 'fire'
                  ? 'bg-[#EF4444] text-white border-[#EF4444]'
                  : 'bg-[#151F2D] text-[#E5E7EB] hover:bg-[#192536] border-[#263548]'
              }`}
            >
              <span>🚒</span>
              <span>Fire Engine</span>
            </button>

            <button
              onClick={() => handleQuickEmergencyDispatch('police')}
              className={`px-2.5 py-1 rounded-md text-xs font-medium transition-colors flex items-center space-x-1.5 border ${
                emergencyActive && emergencyVehicleType === 'police'
                  ? 'bg-[#EF4444] text-white border-[#EF4444]'
                  : 'bg-[#151F2D] text-[#E5E7EB] hover:bg-[#192536] border-[#263548]'
              }`}
            >
              <span>🚓</span>
              <span>Police Patrol</span>
            </button>
          </div>

          <div className="text-[11px] text-[#94A3B8] hidden sm:block">
            {emergencyActive ? (
              <span className="text-[#22C55E] font-medium">
                ● Corridor locked green • Conflicting approaches holding red
              </span>
            ) : (
              <span>Operator single-click corridor clearance</span>
            )}
          </div>
        </div>

        {/* HUD Component */}
        <SimulationHUD
          overview={overview}
          signals={signals}
          agentStatus={agentStatus}
          hardwareStatus={hardwareStatus}
        />

        {/* 2D Intersection Canvas vs Corridor Green Wave View */}
        {viewMode === 'canvas' ? (
          <div className="h-[460px] w-full rounded-xl relative overflow-hidden flex items-center justify-center border border-[#263548] bg-[#0A0E17]">
            {weather === 'rain' && (
              <div className="absolute top-2 left-3 z-20 text-[10px] font-mono bg-[#151F2D]/90 text-[#22B8CF] px-2 py-0.5 rounded border border-[#263548]">
                SURFACE WET: Road friction factor 0.65
              </div>
            )}
            {weather === 'fog' && (
              <div className="absolute top-2 left-3 z-20 text-[10px] font-mono bg-[#151F2D]/90 text-[#94A3B8] px-2 py-0.5 rounded border border-[#263548]">
                LOW VISIBILITY: Braking distance +20%
              </div>
            )}
            <IntersectionRenderer
              approaches={approaches}
              signals={signals}
              telemetryVehicles={telemetryVehicles}
              simTick={tick}
              onSelectVehicle={setSelectedVehicle}
              selectedVehicleId={selectedVehicle?.id}
              activeScenario={activeScenario || overview?.active_scenario || 'normal'}
              scenarioApproach={scenarioApproach || 'North'}
            />
          </div>
        ) : (
          <CorridorSyncMap
            emergencyActive={emergencyActive}
            emergencyRoute={emergencyRoute}
          />
        )}

        {selectedVehicle && (
          <VehicleDetailModal
            vehicle={selectedVehicle}
            onClose={() => setSelectedVehicle(null)}
          />
        )}
      </div>
    </SectionCard>
  );
}
