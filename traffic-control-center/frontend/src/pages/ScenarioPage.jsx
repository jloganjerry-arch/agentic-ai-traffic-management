import React, { useState, useEffect } from 'react';
import {
  RotateCcw,
  Zap,
  Siren,
  AlertTriangle,
  CloudRain,
  Sliders,
  ShieldAlert,
  ShieldCheck,
  ArrowRight,
  MonitorPlay,
} from 'lucide-react';
import { useScenarioStatus } from '../api/queries/useScenarioStatus';
import { useTrafficOverview } from '../api/queries/useTrafficOverview';
import { useEmergencyControl } from '../api/queries/useEmergencyControl';
import { useScenarioStore } from '../store/scenarioStore';
import { useUIStore } from '../store/uiStore';
import { SectionCard } from '../components/layout/SectionCard';
import { StatusBadge } from '../components/layout/StatusBadge';
import { soundEffects } from '../theme/soundEffects';

// Matches exact backend routes_scenario.py & sumo_provider.py scenario keys
const SCENARIOS = [
  {
    id: 'normal',
    label: 'Normal Baseline',
    icon: RotateCcw,
    description: 'Restores nominal baseline traffic distribution and standard AI cycle.',
  },
  {
    id: 'rush_hour',
    label: 'Rush Hour Surge',
    icon: Zap,
    description: 'Increases traffic volume multiplier on the selected target approach.',
  },
  {
    id: 'emergency_corridor',
    label: 'Emergency Corridor',
    icon: Siren,
    description: 'Activates emergency green wave preemption along the selected approach.',
  },
  {
    id: 'accident_blockage',
    label: 'Accident Blockage',
    icon: AlertTriangle,
    description: 'Simulates stalled lane blockage triggering queue buildup and rerouting.',
  },
  {
    id: 'weather_hazard',
    label: 'Weather Hazard',
    icon: CloudRain,
    description: 'Reduces road surface traction and extends yellow clearance duration.',
  },
];

export function ScenarioPage() {
  const { data: scenarioStatus, injectScenario } = useScenarioStatus();
  const { data: overview } = useTrafficOverview();
  const { triggerEmergencyCorridor } = useEmergencyControl();

  const {
    activeScenario,
    scenarioApproach,
    scenarioIntensity,
    scenarioImpact,
    emergencyVehicleType,
    emergencyActive,
    emergencyRoute,
    setScenario,
    syncFromBackend,
    setEmergencyDispatch,
  } = useScenarioStore();

  const [selectedApproach, setSelectedApproach] = useState(scenarioApproach || 'North');
  const [intensity, setIntensity] = useState(scenarioIntensity || 1.5);
  const [selectedVehicleType, setSelectedVehicleType] = useState(emergencyVehicleType || 'ambulance');
  const [selectedCorridor, setSelectedCorridor] = useState(emergencyRoute || 'North-South');
  const [chosenScenarioId, setChosenScenarioId] = useState(null);
  const setActiveWorkspace = useUIStore((s) => s.setActiveWorkspace);

  const handleGoToLiveSimulation = () => {
    soundEffects.playClick();
    setActiveWorkspace('simulation');
  };

  useEffect(() => {
    if (scenarioStatus) {
      syncFromBackend(scenarioStatus);
      if (scenarioStatus.approach) setSelectedApproach(scenarioStatus.approach);
      if (scenarioStatus.intensity) setIntensity(scenarioStatus.intensity);
    }
  }, [scenarioStatus, syncFromBackend]);

  const currentScenarioId = overview?.active_scenario || scenarioStatus?.active_scenario || activeScenario || 'normal';
  const currentDescription = overview?.scenario_impact || scenarioStatus?.description || scenarioImpact;
  const isEmergencyActive =
    emergencyActive || overview?.ai_control_mode === 'EMERGENCY_GREEN_CORRIDOR';

  const handleInject = (scenarioId) => {
    soundEffects.playClick();
    setChosenScenarioId(scenarioId);
    injectScenario.mutate(
      {
        scenario: scenarioId,
        approach: selectedApproach,
        intensity: Number(intensity),
        details: { timestamp: new Date().toISOString() },
      },
      {
        onSuccess: (res) => {
          setScenario(
            res?.active_scenario || scenarioId,
            selectedApproach,
            Number(intensity),
            res?.description || ''
          );
        },
      }
    );
  };

  const handleEmergencyToggle = (activate) => {
    if (activate) soundEffects.playEmergencySiren();
    else soundEffects.playClick();

    setEmergencyDispatch(selectedVehicleType, selectedCorridor, activate);
    if (activate) setChosenScenarioId('emergency_corridor');
    triggerEmergencyCorridor.mutate({
      active: activate,
      direction: selectedCorridor,
      vehicle_type: selectedVehicleType,
    });
  };

  return (
    <div className="space-y-6">
      {/* 1. Traffic Scenario Injector */}
      <SectionCard
        title="Simulation Scenario Injector"
        subtitle="Real-time stress scenarios backed by POST /api/v1/scenario"
        icon={Sliders}
        action={
          <div className="flex flex-wrap items-center gap-2.5">
            <StatusBadge variant={currentScenarioId === 'normal' ? 'success' : 'warning'} dot>
              Active: {currentScenarioId.replace('_', ' ').toUpperCase()}
            </StatusBadge>
            <button
              type="button"
              onClick={handleGoToLiveSimulation}
              className="px-3 py-1.5 rounded-lg bg-[#1579E6]/20 hover:bg-[#1579E6]/30 border border-[#3B82F6]/50 text-[#93C5FD] hover:text-white text-xs font-semibold flex items-center gap-1.5 transition-colors"
            >
              <MonitorPlay className="w-3.5 h-3.5" />
              <span>Live Simulation</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </button>
          </div>
        }
      >
        <div className="space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-4 bg-[#11161D] border border-[#273242] rounded-lg p-3.5 text-sm">
            <div className="flex flex-wrap items-center gap-4">
              <div className="flex items-center gap-2">
                <span className="text-[#9CA3AF]">Target Approach:</span>
                <select
                  value={selectedApproach}
                  onChange={(e) => setSelectedApproach(e.target.value)}
                  className="bg-[#171E28] border border-[#273242] rounded-md px-3 py-1.5 text-[#F3F4F6] focus:outline-none focus:border-[#3B82F6]"
                >
                  <option value="North">North</option>
                  <option value="South">South</option>
                  <option value="East">East</option>
                  <option value="West">West</option>
                </select>
              </div>

              <div className="flex items-center gap-2.5">
                <span className="text-[#9CA3AF]">Intensity:</span>
                <input
                  type="range"
                  min="0.5"
                  max="3.0"
                  step="0.1"
                  value={intensity}
                  onChange={(e) => setIntensity(Number(e.target.value))}
                  className="w-28 accent-[#3B82F6] cursor-pointer"
                />
                <span className="font-mono font-semibold text-[#60A5FA] min-w-[2.5rem]">
                  {Number(intensity).toFixed(1)}x
                </span>
              </div>
            </div>

            {currentScenarioId !== 'normal' && (
              <button
                type="button"
                onClick={() => handleInject('normal')}
                disabled={injectScenario.isPending}
                className="px-3.5 py-1.5 rounded-lg bg-[#1E2734] hover:bg-[#273242] border border-[#273242] text-[#F3F4F6] text-sm font-medium flex items-center gap-1.5 transition-colors"
              >
                <RotateCcw className="w-4 h-4" />
                <span>Reset to Normal</span>
              </button>
            )}
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3.5">
            {SCENARIOS.map((sc) => {
              const Icon = sc.icon;
              const isActive = currentScenarioId === sc.id;
              return (
                <button
                  key={sc.id}
                  type="button"
                  onClick={() => handleInject(sc.id)}
                  disabled={injectScenario.isPending}
                  className={`text-left p-4 rounded-xl border transition-colors flex flex-col justify-between gap-3 ${
                    isActive
                      ? 'bg-[#3B82F6]/12 border-[#3B82F6]/50 text-[#F3F4F6]'
                      : 'bg-[#11161D] border-[#273242] hover:border-[#35445A] text-[#9CA3AF] hover:text-[#F3F4F6]'
                  }`}
                >
                  <div className="space-y-2">
                    <div className="flex items-center justify-between">
                      <Icon className={`w-4 h-4 ${isActive ? 'text-[#60A5FA]' : 'text-[#6B7280]'}`} />
                      {isActive && <StatusBadge variant="info">ACTIVE</StatusBadge>}
                    </div>
                    <div className="text-sm font-semibold text-[#F3F4F6]">{sc.label}</div>
                    <p className="text-xs text-[#9CA3AF] leading-relaxed">{sc.description}</p>
                  </div>
                  <div className="text-xs font-mono text-[#6B7280] pt-2 border-t border-[#273242]">
                    key: {sc.id}
                  </div>
                </button>
              );
            })}
          </div>

          <div className="bg-[#11161D] border border-[#273242] rounded-lg p-3.5 text-sm flex flex-wrap items-center justify-between gap-3">
            <div className="min-w-0 flex-1">
              <span className="text-[#9CA3AF] mr-2">Backend Scenario Impact:</span>
              <span className="text-[#F3F4F6]">{currentDescription}</span>
              {injectScenario.isError && (
                <span className="text-[#EF4444] ml-3">Failed to reach /api/v1/scenario</span>
              )}
            </div>
            {(chosenScenarioId || currentScenarioId !== 'normal') && (
              <button
                type="button"
                onClick={handleGoToLiveSimulation}
                disabled={injectScenario.isPending}
                className="px-4 py-2 rounded-lg bg-[#1579E6] hover:bg-[#2563EB] text-white text-xs sm:text-sm font-semibold flex items-center gap-2 shadow-sm transition-colors shrink-0"
              >
                <MonitorPlay className="w-4 h-4" />
                <span>
                  Open Live Simulation ({(chosenScenarioId || currentScenarioId).replace('_', ' ').replace(/\b\w/g, (c) => c.toUpperCase())})
                </span>
                <ArrowRight className="w-4 h-4" />
              </button>
            )}
          </div>
        </div>
      </SectionCard>

      {/* 2. Emergency Corridor Preemption Controls */}
      <SectionCard
        title="Emergency Vehicle Corridor Preemption"
        subtitle="Dedicated green wave override via POST /api/v1/signals/emergency-corridor"
        icon={ShieldAlert}
        action={
          <StatusBadge variant={isEmergencyActive ? 'danger' : 'success'} dot>
            {isEmergencyActive ? 'CORRIDOR ACTIVE' : 'STANDBY'}
          </StatusBadge>
        }
      >
        <div className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="space-y-2">
              <label className="text-sm text-[#9CA3AF] block">Priority Vehicle Type</label>
              <div className="grid grid-cols-3 gap-2.5">
                {[
                  { id: 'ambulance', label: 'Ambulance' },
                  { id: 'fire', label: 'Fire Engine' },
                  { id: 'police', label: 'Police' },
                ].map((v) => (
                  <button
                    key={v.id}
                    type="button"
                    onClick={() => {
                      soundEffects.playClick();
                      setSelectedVehicleType(v.id);
                    }}
                    className={`py-2.5 px-3 rounded-lg text-sm font-medium border transition-colors ${
                      selectedVehicleType === v.id
                        ? 'bg-[#3B82F6]/15 border-[#3B82F6]/40 text-[#F3F4F6]'
                        : 'bg-[#11161D] border-[#273242] text-[#9CA3AF] hover:text-[#F3F4F6]'
                    }`}
                  >
                    {v.label}
                  </button>
                ))}
              </div>
            </div>

            <div className="space-y-2">
              <label className="text-sm text-[#9CA3AF] block">Target Corridor</label>
              <div className="grid grid-cols-2 gap-2.5">
                {[
                  { id: 'North-South', label: 'North ⇄ South' },
                  { id: 'East-West', label: 'East ⇄ West' },
                ].map((c) => (
                  <button
                    key={c.id}
                    type="button"
                    onClick={() => {
                      soundEffects.playClick();
                      setSelectedCorridor(c.id);
                    }}
                    className={`py-2.5 px-3 rounded-lg text-sm font-medium border transition-colors ${
                      selectedCorridor === c.id
                        ? 'bg-[#3B82F6]/15 border-[#3B82F6]/40 text-[#F3F4F6]'
                        : 'bg-[#11161D] border-[#273242] text-[#9CA3AF] hover:text-[#F3F4F6]'
                    }`}
                  >
                    {c.label}
                  </button>
                ))}
              </div>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-3">
            {isEmergencyActive ? (
              <button
                type="button"
                onClick={() => handleEmergencyToggle(false)}
                disabled={triggerEmergencyCorridor.isPending}
                className="px-4 py-2.5 rounded-lg bg-[#22C55E]/15 hover:bg-[#22C55E]/25 border border-[#22C55E]/40 text-[#22C55E] text-sm font-medium flex items-center gap-2 transition-colors"
              >
                <ShieldCheck className="w-4 h-4" />
                <span>Disengage Emergency Corridor & Restore AI Cycle</span>
              </button>
            ) : (
              <button
                type="button"
                onClick={() => handleEmergencyToggle(true)}
                disabled={triggerEmergencyCorridor.isPending}
                className="px-4 py-2.5 rounded-lg bg-[#EF4444]/15 hover:bg-[#EF4444]/25 border border-[#EF4444]/40 text-[#FCA5A5] text-sm font-medium flex items-center gap-2 transition-colors"
              >
                <Siren className="w-4 h-4 text-[#EF4444]" />
                <span>Activate Green Corridor ({selectedCorridor})</span>
              </button>
            )}
            {isEmergencyActive && (
              <button
                type="button"
                onClick={handleGoToLiveSimulation}
                className="px-4 py-2.5 rounded-lg bg-[#1579E6] hover:bg-[#2563EB] text-white text-sm font-semibold flex items-center gap-2 transition-colors"
              >
                <MonitorPlay className="w-4 h-4" />
                <span>View Emergency Corridor in Live Simulation</span>
                <ArrowRight className="w-4 h-4" />
              </button>
            )}
          </div>
        </div>
      </SectionCard>
    </div>
  );
}
