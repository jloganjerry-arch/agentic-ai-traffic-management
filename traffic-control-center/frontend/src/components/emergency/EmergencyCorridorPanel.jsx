import React, { useState, useEffect } from 'react';
import { SectionCard } from '../layout/SectionCard';
import { useTrafficOverview } from '../../api/queries/useTrafficOverview';
import { useEmergencyControl } from '../../api/queries/useEmergencyControl';
import { useScenarioStore } from '../../store/scenarioStore';
import { soundEffects } from '../../theme/soundEffects';
import { ShieldAlert, Siren, Truck, ShieldCheck, Compass } from 'lucide-react';

export function EmergencyCorridorPanel() {
  const { data: overview, refetch } = useTrafficOverview();
  const { triggerEmergencyCorridor } = useEmergencyControl();
  const { 
    emergencyVehicleType, 
    emergencyActive, 
    emergencyRoute, 
    setEmergencyDispatch 
  } = useScenarioStore();

  const [selectedVehicleType, setSelectedVehicleType] = useState(emergencyVehicleType || 'ambulance');
  const [selectedCorridor, setSelectedCorridor] = useState(emergencyRoute || 'North-South');

  useEffect(() => {
    if (emergencyVehicleType) {
      setSelectedVehicleType(emergencyVehicleType);
    }
    if (emergencyRoute) {
      setSelectedCorridor(emergencyRoute);
    }
  }, [emergencyVehicleType, emergencyRoute]);

  const emergencyCount = overview?.emergency_vehicle_count ?? (emergencyActive ? 1 : 0);
  const isCorridorActive = emergencyActive || overview?.ai_control_mode === 'EMERGENCY_GREEN_CORRIDOR';

  const handleSelectVehicle = (vId) => {
    soundEffects.playClick();
    setSelectedVehicleType(vId);
    if (isCorridorActive) {
      setEmergencyDispatch(vId, selectedCorridor, true);
      triggerEmergencyCorridor.mutate({
        active: true,
        direction: selectedCorridor,
        vehicle_type: vId,
      });
    }
  };

  const handleSelectCorridor = (cId) => {
    soundEffects.playClick();
    setSelectedCorridor(cId);
    if (isCorridorActive) {
      setEmergencyDispatch(selectedVehicleType, cId, true);
      triggerEmergencyCorridor.mutate({
        active: true,
        direction: cId,
        vehicle_type: selectedVehicleType,
      });
    }
  };

  const handleActivateCorridor = () => {
    soundEffects.playEmergencySiren();
    setEmergencyDispatch(selectedVehicleType, selectedCorridor, true);
    triggerEmergencyCorridor.mutate({
      active: true,
      direction: selectedCorridor,
      vehicle_type: selectedVehicleType,
    }, {
      onSuccess: () => refetch()
    });
  };

  const handleDeactivateCorridor = () => {
    soundEffects.playClick();
    setEmergencyDispatch(selectedVehicleType, selectedCorridor, false);
    triggerEmergencyCorridor.mutate({
      active: false,
      direction: selectedCorridor,
      vehicle_type: selectedVehicleType,
    }, {
      onSuccess: () => refetch()
    });
  };

  return (
    <SectionCard title="Emergency Vehicle Corridor Control" icon={ShieldAlert}>
      <div className={`p-4 rounded-xl border transition-colors ${
        isCorridorActive ? 'bg-[#241216] border-[#EF4444]' : 'bg-[#151F2D] border-[#263548]'
      }`}>
        {/* Status Header */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2.5 pb-3 mb-3 border-b border-[#263548]">
          <div className="flex items-center space-x-3">
            <div className={`p-2 rounded-lg ${
              isCorridorActive ? 'bg-[#EF4444] text-white' : 'bg-[#192536] text-[#EF4444] border border-[#263548]'
            }`}>
              <Siren className="w-4 h-4" />
            </div>
            <div>
              <div className="flex items-center space-x-2">
                <h4 className="text-xs font-bold uppercase tracking-wider text-[#E5E7EB]">
                  Emergency Signal Preemption
                </h4>
                <span className={`text-[10px] font-mono font-bold px-2 py-0.5 rounded border ${
                  isCorridorActive
                    ? 'bg-[#EF4444] text-white border-[#EF4444]'
                    : 'bg-[#192536] text-[#22C55E] border-[#22C55E]/30'
                }`}>
                  {isCorridorActive ? '● CORRIDOR ACTIVE' : '● STANDBY'}
                </span>
              </div>
              <p className="text-[11px] text-[#94A3B8] mt-0.5">
                Locks green wave priority on target arterial. Conflicting traffic held at RED clearance.
              </p>
            </div>
          </div>

          <div className="flex items-center space-x-2 bg-[#0F1720] px-3 py-1.5 rounded-lg border border-[#263548] text-xs shrink-0">
            <Truck className="w-3.5 h-3.5 text-[#22B8CF]" />
            <span className="text-[#E5E7EB] font-medium font-mono text-xs">
              {emergencyCount} Active Priority Units
            </span>
          </div>
        </div>

        {/* Vehicle & Route Selectors */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3 mb-3">
          {/* Vehicle Type */}
          <div className="space-y-1.5">
            <label className="text-[10px] font-semibold text-[#94A3B8] uppercase tracking-wider block">
              Vehicle Type:
            </label>
            <div className="grid grid-cols-3 gap-2">
              {[
                { id: 'ambulance', label: 'Ambulance 🚑' },
                { id: 'fire', label: 'Fire Truck 🚒' },
                { id: 'police', label: 'Police 🚓' },
              ].map((v) => (
                <button
                  key={v.id}
                  onClick={() => handleSelectVehicle(v.id)}
                  className={`py-2 px-2 rounded-lg text-xs font-medium border text-center transition-colors ${
                    selectedVehicleType === v.id
                      ? 'bg-[#192536] text-[#22B8CF] border-[#22B8CF]'
                      : 'bg-[#0F1720] text-[#94A3B8] border-[#263548] hover:text-[#E5E7EB]'
                  }`}
                >
                  {v.label}
                </button>
              ))}
            </div>
          </div>

          {/* Target Corridor */}
          <div className="space-y-1.5">
            <label className="text-[10px] font-semibold text-[#94A3B8] uppercase tracking-wider block">
              Target Priority Corridor:
            </label>
            <div className="grid grid-cols-2 gap-2">
              {[
                { id: 'North-South', label: 'North ⇄ South (Arterial)' },
                { id: 'East-West', label: 'East ⇄ West (Boulevard)' },
              ].map((c) => (
                <button
                  key={c.id}
                  onClick={() => handleSelectCorridor(c.id)}
                  className={`py-2 px-2 rounded-lg text-xs font-medium border text-center transition-colors ${
                    selectedCorridor === c.id
                      ? 'bg-[#192536] text-[#22B8CF] border-[#22B8CF]'
                      : 'bg-[#0F1720] text-[#94A3B8] border-[#263548] hover:text-[#E5E7EB]'
                  }`}
                >
                  {c.label}
                </button>
              ))}
            </div>
          </div>
        </div>

        {/* Action Button */}
        <div>
          {isCorridorActive ? (
            <button
              onClick={handleDeactivateCorridor}
              className="w-full py-2.5 px-4 bg-[#192536] hover:bg-[#263548] text-[#E5E7EB] border border-[#263548] hover:border-[#22C55E] rounded-lg text-xs font-semibold transition-colors flex items-center justify-center space-x-2 cursor-pointer"
            >
              <ShieldCheck className="w-4 h-4 text-[#22C55E]" />
              <span>DISENGAGE EMERGENCY CORRIDOR (RESTORE AUTOMATIC CYCLES)</span>
            </button>
          ) : (
            <button
              onClick={handleActivateCorridor}
              className="w-full py-2.5 px-4 bg-[#2A161A] hover:bg-[#381B20] text-[#E5E7EB] border border-[#991B1B] hover:border-[#EF4444] rounded-lg text-xs font-semibold transition-colors flex items-center justify-center space-x-2 cursor-pointer"
            >
              <Siren className="w-4 h-4 text-[#EF4444]" />
              <span>ACTIVATE GREEN PREEMPTION WAVE ON {selectedCorridor.toUpperCase()}</span>
            </button>
          )}
        </div>
      </div>
    </SectionCard>
  );
}
