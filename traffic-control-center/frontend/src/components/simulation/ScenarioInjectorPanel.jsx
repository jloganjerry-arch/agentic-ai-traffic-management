import React, { useState } from 'react';
import axios from 'axios';
import { 
  Zap, 
  Siren, 
  AlertTriangle, 
  CloudRain, 
  RotateCcw, 
  Activity,
  Sliders,
  CheckCircle2
} from 'lucide-react';
import { useTrafficOverview } from '../../api/queries/useTrafficOverview';
import { useScenarioStore } from '../../store/scenarioStore';
import { soundEffects } from '../../theme/soundEffects';

const SCENARIOS = [
  {
    id: 'normal',
    label: 'Nominal Baseline',
    icon: RotateCcw,
    description: 'Standard urban traffic distribution with balanced green phase allocations.',
    impact: 'Nominal baseline traffic flow (30s NS / 30s EW).'
  },
  {
    id: 'rush_hour',
    label: 'Rush Hour Surge',
    icon: Zap,
    description: 'Spikes vehicle influx by up to 2.2x on target approach.',
    impact: 'Expands green duration on high-density approach to prevent spillback.'
  },
  {
    id: 'emergency_corridor',
    label: 'Emergency Priority',
    icon: Siren,
    description: 'Simulates an approaching priority responder along the arterial.',
    impact: 'Instant green wave preemption; conflicting signals locked RED.'
  },
  {
    id: 'accident_blockage',
    label: 'Lane Obstruction',
    icon: AlertTriangle,
    description: 'Simulates a disabled vehicle blocking an approach lane.',
    impact: 'Re-allocates green split to bypass lane and throttles upstream feed.'
  },
  {
    id: 'inclement_weather',
    label: 'Inclement Weather',
    icon: CloudRain,
    description: 'Reduces surface friction and extends vehicle headway buffers.',
    impact: 'Extends yellow clearance (+1.5s) and all-red interval (+1.0s) for safe stopping.'
  }
];

export function ScenarioInjectorPanel({ onScenarioChange }) {
  const { data: overview, refetch } = useTrafficOverview();
  const { 
    activeScenario, 
    scenarioApproach, 
    scenarioIntensity, 
    scenarioImpact, 
    setScenario 
  } = useScenarioStore();

  const [selectedApproach, setSelectedApproach] = useState(scenarioApproach || 'North');
  const [intensity, setIntensity] = useState(scenarioIntensity || 1.5);
  const [isInjecting, setIsInjecting] = useState(false);

  const handleInject = async (scenarioId) => {
    soundEffects.playClick();
    setIsInjecting(true);
    try {
      const response = await axios.post('/api/scenario/inject', {
        scenario_id: scenarioId,
        approach: selectedApproach,
        intensity: parseFloat(intensity),
        details: { timestamp: new Date().toISOString() }
      });

      if (response.data?.description) {
        setScenario(scenarioId, selectedApproach, parseFloat(intensity), response.data.description);
      }
      if (onScenarioChange) {
        onScenarioChange(scenarioId, selectedApproach);
      }
      refetch();
    } catch (err) {
      if (onScenarioChange) {
        onScenarioChange(scenarioId, selectedApproach);
      }
    } finally {
      setIsInjecting(false);
    }
  };

  const activeObj = SCENARIOS.find(s => s.id === activeScenario) || SCENARIOS[0];
  const aiFeedback = scenarioImpact || activeObj.impact;

  return (
    <div className="bg-[#151F2D] rounded-xl p-4 border border-[#263548] space-y-3.5 select-none">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2.5 border-b border-[#263548] pb-3">
        <div className="flex items-center space-x-2.5">
          <div className="p-2 rounded-lg bg-[#192536] border border-[#263548] text-[#22B8CF]">
            <Sliders className="w-4 h-4" />
          </div>
          <div>
            <div className="flex items-center space-x-2">
              <h2 className="text-xs font-bold uppercase tracking-wider text-[#E5E7EB]">
                Traffic Scenario Injector
              </h2>
              <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-[#192536] text-[#22B8CF] border border-[#22B8CF]/30">
                Stress-Testing Tool
              </span>
            </div>
            <p className="text-[11px] text-[#94A3B8]">
              Simulate traffic anomalies and observe dynamic signal timing adaptation
            </p>
          </div>
        </div>

        {/* Target Approach & Multiplier Controls */}
        <div className="flex items-center space-x-2.5 bg-[#0F1720] px-3 py-1.5 rounded-lg border border-[#263548] text-xs font-mono">
          <div className="flex items-center space-x-1.5">
            <span className="text-[#94A3B8] text-[11px]">Target:</span>
            <select
              value={selectedApproach}
              onChange={(e) => {
                soundEffects.playClick();
                setSelectedApproach(e.target.value);
              }}
              className="bg-[#151F2D] text-[#E5E7EB] border border-[#263548] rounded px-2 py-0.5 text-xs focus:outline-none focus:border-[#22B8CF] cursor-pointer"
            >
              <option value="North">North (Arterial)</option>
              <option value="South">South (Arterial)</option>
              <option value="East">East (Boulevard)</option>
              <option value="West">West (Boulevard)</option>
            </select>
          </div>

          <span className="text-[#263548]">|</span>

          <div className="flex items-center space-x-1.5">
            <span className="text-[#94A3B8] text-[11px]">Surge:</span>
            <span className="text-[#22B8CF] font-bold min-w-[2rem]">{intensity}x</span>
            <input
              type="range"
              min="1.0"
              max="2.5"
              step="0.2"
              value={intensity}
              onChange={(e) => setIntensity(e.target.value)}
              className="w-16 h-1 bg-[#192536] rounded appearance-none cursor-pointer accent-[#22B8CF]"
            />
          </div>
        </div>
      </div>

      {/* Scenario Presets Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-2.5">
        {SCENARIOS.map((sc) => {
          const Icon = sc.icon;
          const isActive = (activeScenario || 'normal') === sc.id;

          return (
            <button
              key={sc.id}
              onClick={() => handleInject(sc.id)}
              disabled={isInjecting}
              className={`text-left p-3 rounded-lg border transition-colors flex flex-col justify-between ${
                isActive
                  ? 'bg-[#192536] border-[#22B8CF] text-[#E5E7EB]'
                  : 'bg-[#0F1720] border-[#263548] text-[#94A3B8] hover:bg-[#151F2D] hover:text-[#E5E7EB]'
              }`}
            >
              <div className="space-y-1.5">
                <div className="flex items-center justify-between">
                  <div className={`p-1.5 rounded ${isActive ? 'text-[#22B8CF]' : 'text-[#64748B]'}`}>
                    <Icon className="w-4 h-4" />
                  </div>
                  {isActive && (
                    <span className="w-1.5 h-1.5 rounded-full bg-[#22B8CF]" />
                  )}
                </div>
                <h3 className="text-xs font-semibold leading-tight text-[#E5E7EB]">
                  {sc.label}
                </h3>
                <p className="text-[10px] text-[#94A3B8] line-clamp-2 leading-relaxed">
                  {sc.description}
                </p>
              </div>

              <div className="mt-2.5 pt-2 border-t border-[#263548] text-[9px] font-mono">
                <span className={isActive ? 'text-[#22B8CF] font-medium' : 'text-[#64748B]'}>
                  {isActive ? '● INJECTED' : 'READY TO APPLY'}
                </span>
              </div>
            </button>
          );
        })}
      </div>

      {/* Operational Feedback Bar */}
      <div className="bg-[#0F1720] border border-[#263548] p-2.5 rounded-lg flex items-center justify-between text-xs">
        <div className="flex items-center space-x-2">
          <Activity className="w-3.5 h-3.5 text-[#22B8CF]" />
          <span className="text-[#94A3B8] text-[11px]">System Response:</span>
          <span className="text-[#E5E7EB] font-medium text-xs">{aiFeedback}</span>
        </div>
        <span className="text-[10px] font-mono text-[#22C55E] flex items-center space-x-1">
          <CheckCircle2 className="w-3 h-3" />
          <span>NOMINAL RESPONSE</span>
        </span>
      </div>
    </div>
  );
}
