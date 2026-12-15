import React from 'react';
import { Siren, X, ShieldAlert, Check } from 'lucide-react';
import { useScenarioStore } from '../../store/scenarioStore';
import { useEmergencyControl } from '../../api/queries/useEmergencyControl';
import { soundEffects } from '../../theme/soundEffects';

export function SimpleEmergencyControls() {
  const { emergencyActive, emergencyVehicleType, setEmergencyDispatch } = useScenarioStore();
  const { triggerEmergencyCorridor } = useEmergencyControl();

  const handleDispatch = (vType) => {
    const nextActive = !emergencyActive || emergencyVehicleType !== vType;

    if (nextActive) {
      soundEffects.playEmergencySiren();
    } else {
      soundEffects.playClick();
    }

    setEmergencyDispatch(vType, 'North-South', nextActive);
    triggerEmergencyCorridor.mutate({
      active: nextActive,
      direction: 'North-South',
      vehicle_type: vType,
    });
  };

  const handleReset = () => {
    soundEffects.playClick();
    setEmergencyDispatch('ambulance', 'North-South', false);
    triggerEmergencyCorridor.mutate({
      active: false,
      direction: 'North-South',
      vehicle_type: 'ambulance',
    });
  };

  return (
    <div className={`p-4 rounded-xl border select-none space-y-3 transition-colors ${
      emergencyActive ? 'bg-[#241216] border-[#EF4444]' : 'bg-[#151F2D] border-[#263548]'
    }`}>
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-[#263548] pb-2.5">
        <div className="flex items-center space-x-2">
          <div className={`p-1.5 rounded-lg ${
            emergencyActive ? 'bg-[#EF4444] text-white' : 'bg-[#192536] text-[#EF4444] border border-[#263548]'
          }`}>
            <Siren className="w-4 h-4" />
          </div>
          <div>
            <h3 className="text-xs font-bold uppercase tracking-wider text-[#E5E7EB]">
              Emergency Preemption Controls
            </h3>
            <p className="text-[11px] text-[#94A3B8]">
              Immediate green light corridor override for first responders
            </p>
          </div>
        </div>

        {emergencyActive && (
          <button
            onClick={handleReset}
            className="flex items-center space-x-1.5 px-3 py-1 rounded-md bg-[#192536] hover:bg-[#263548] text-xs font-semibold text-[#E5E7EB] border border-[#263548] hover:border-[#22C55E] transition-colors"
          >
            <X className="w-3.5 h-3.5 text-[#EF4444]" />
            <span>Restore Normal Cycles</span>
          </button>
        )}
      </div>

      {emergencyActive ? (
        <div className="p-3 rounded-lg bg-[#151F2D] border border-[#EF4444]/40 flex items-center justify-between">
          <div className="flex items-center space-x-2 text-xs">
            <span className="w-2 h-2 rounded-full bg-[#EF4444] animate-pulse" />
            <span className="font-semibold text-[#E5E7EB]">
              Priority corridor engaged for <span className="text-[#EF4444] uppercase font-bold">{emergencyVehicleType}</span>. Conflicting approaches holding RED.
            </span>
          </div>
          <button
            onClick={handleReset}
            className="text-xs font-bold text-[#EF4444] hover:underline ml-3 shrink-0"
          >
            Disengage
          </button>
        </div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-2.5 pt-0.5">
          <button
            onClick={() => handleDispatch('ambulance')}
            className="flex items-center justify-center space-x-2 p-2.5 rounded-lg bg-[#192536] border border-[#263548] hover:border-[#EF4444]/60 text-[#E5E7EB] text-xs font-medium transition-colors"
          >
            <span className="text-sm">🚑</span>
            <span>Ambulance</span>
          </button>

          <button
            onClick={() => handleDispatch('fire')}
            className="flex items-center justify-center space-x-2 p-2.5 rounded-lg bg-[#192536] border border-[#263548] hover:border-[#EF4444]/60 text-[#E5E7EB] text-xs font-medium transition-colors"
          >
            <span className="text-sm">🚒</span>
            <span>Fire Engine</span>
          </button>

          <button
            onClick={() => handleDispatch('police')}
            className="flex items-center justify-center space-x-2 p-2.5 rounded-lg bg-[#192536] border border-[#263548] hover:border-[#EF4444]/60 text-[#E5E7EB] text-xs font-medium transition-colors"
          >
            <span className="text-sm">🚓</span>
            <span>Police Patrol</span>
          </button>
        </div>
      )}
    </div>
  );
}
