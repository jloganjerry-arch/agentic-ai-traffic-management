import React, { memo, useMemo, useState } from 'react';
import { VehicleRenderer } from './VehicleRenderer';
import { SignalRenderer } from './SignalRenderer';
import { useIntersectionSimulation } from './useIntersectionSimulation';
import { DEFAULT_NETWORK_META } from './3d/sumoCoordTransform';

/**
 * IntersectionRenderer - 2D Indian Left-Hand Driving (LHD) 4-Way Junction Visualizer.
 * Uses the shared useIntersectionSimulation engine so 2D and 3D views stay 100% synchronized.
 */
export const IntersectionRenderer = memo(function IntersectionRenderer({
  telemetryVehicles = null,
  networkMeta = DEFAULT_NETWORK_META,
  approaches = [],
  signals = [],
  simTick = 0,
  onSelectVehicle,
  selectedVehicleId,
  activeScenario = 'normal',
  scenarioApproach = 'North',
  indianFreeLeft = true,
  selectedVehicleClass = 'all',
}) {
  const [hoveredVehicle, setHoveredVehicle] = useState(null);

  const {
    vehicles: rawDisplayVehicles,
    isLiveSumoTelemetry,
    emergencyActive,
    emergencyRoute,
    emergencyVehicleType,
    signalMode,
  } = useIntersectionSimulation({
    telemetryVehicles,
    approaches,
    signals,
    simTick,
    selectedVehicleId,
    hoveredVehicleId: hoveredVehicle?.id,
    activeScenario,
    scenarioApproach,
    indianFreeLeft,
    selectedVehicleClass,
  });

  // Map real metric SUMO coordinates onto the 400x400 SVG canvas cleanly when live telemetry is active
  const displayVehicles = useMemo(() => {
    if (!isLiveSumoTelemetry) return rawDisplayVehicles;
    const cx = Number(networkMeta?.center_x ?? 250.0);
    const cy = Number(networkMeta?.center_y ?? 250.0);
    return rawDisplayVehicles.map((v) => ({
      ...v,
      x: 200 + (Number(v.x ?? cx) - cx) * 2.1,
      y: 200 - (Number(v.y ?? cy) - cy) * 2.1,
    }));
  }, [rawDisplayVehicles, isLiveSumoTelemetry, networkMeta?.center_x, networkMeta?.center_y]);

  const getGantryMessage = (dir) => {
    const isTarget = scenarioApproach?.toLowerCase().includes(dir.toLowerCase());
    if (emergencyActive || activeScenario === 'emergency_corridor') {
      const isEmergency =
        emergencyRoute?.toLowerCase().includes(dir.toLowerCase()) || isTarget;
      return isEmergency
        ? `EMERGENCY ${emergencyVehicleType?.toUpperCase()} CORRIDOR • LHD PRIORITY`
        : `HOLD - CROSS TRAFFIC EMERGENCY CORRIDOR LOCK`;
    }
    if (activeScenario === 'rush_hour' && isTarget) {
      return `RUSH HOUR SURGE • AI EXPANDING GREEN`;
    }
    if (activeScenario === 'accident_blockage' && isTarget) {
      return `LEFT LANE BLOCKED • MERGE RIGHT TOWARD MEDIAN`;
    }
    if (activeScenario === 'weather_hazard') {
      return `WET SURFACE • EXTENDED CLEARANCE • LHD`;
    }
    return `INDIAN LHD • AI-SYNCED • ${indianFreeLeft && signalMode !== 'one_by_one' ? 'FREE-LEFT ON' : 'PROTECTED PHASES'}`;
  };

  return (
    <div className="relative w-full h-full flex items-center justify-center select-none overflow-hidden rounded-xl bg-[#0B0F14]">
      <svg viewBox="0 0 400 400" className="w-full h-full max-w-[560px] max-h-[560px]">
        <defs>
          <linearGradient id="headlightBeamGrad" x1="0" y1="1" x2="0" y2="0">
            <stop offset="0%" stopColor="rgba(254, 240, 138, 0.45)" />
            <stop offset="100%" stopColor="rgba(254, 240, 138, 0)" />
          </linearGradient>
          <linearGradient id="emergencyWaveGrad" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="rgba(34, 197, 94, 0.25)" />
            <stop offset="50%" stopColor="rgba(34, 197, 94, 0.1)" />
            <stop offset="100%" stopColor="rgba(34, 197, 94, 0.25)" />
          </linearGradient>
          <linearGradient id="surgeHeatGrad" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="rgba(245, 158, 11, 0.22)" />
            <stop offset="100%" stopColor="rgba(245, 158, 11, 0.08)" />
          </linearGradient>
        </defs>

        <rect width="400" height="400" fill="#0B0F14" />

        {/* Roads */}
        <rect x="170" y="0" width="60" height="400" fill="#161B22" stroke="#273242" strokeWidth="1" />
        <rect x="0" y="170" width="400" height="60" fill="#161B22" stroke="#273242" strokeWidth="1" />
        <rect x="170" y="170" width="60" height="60" fill="#1B222C" stroke="#334155" strokeWidth="1.2" />

        {/* Center Median Dividers */}
        <line x1="200" y1="0" x2="200" y2="170" stroke="#F59E0B" strokeWidth="1.5" strokeDasharray="6 4" opacity="0.8" />
        <line x1="200" y1="230" x2="200" y2="400" stroke="#F59E0B" strokeWidth="1.5" strokeDasharray="6 4" opacity="0.8" />
        <line x1="0" y1="200" x2="170" y2="200" stroke="#F59E0B" strokeWidth="1.5" strokeDasharray="6 4" opacity="0.8" />
        <line x1="230" y1="200" x2="400" y2="200" stroke="#F59E0B" strokeWidth="1.5" strokeDasharray="6 4" opacity="0.8" />

        {/* Indian LHD Inductive Sensor Loops (Incoming Left Carriageways) */}
        <rect x="205" y="152" width="20" height="12" rx="1.5" fill="none" stroke="#38BDF8" strokeWidth="1" strokeDasharray="2 2" opacity="0.7" />
        <rect x="175" y="236" width="20" height="12" rx="1.5" fill="none" stroke="#38BDF8" strokeWidth="1" strokeDasharray="2 2" opacity="0.7" />
        <rect x="152" y="175" width="12" height="20" rx="1.5" fill="none" stroke="#38BDF8" strokeWidth="1" strokeDasharray="2 2" opacity="0.7" />
        <rect x="236" y="205" width="12" height="20" rx="1.5" fill="none" stroke="#38BDF8" strokeWidth="1" strokeDasharray="2 2" opacity="0.7" />

        {/* Indian LHD Directional Pavement Arrows (Keep Left) */}
        <g opacity="0.65">
          {/* North incoming (x=215, heading South) */}
          <path d="M 215,75 L 215,95 M 211,90 L 215,95 L 219,90" stroke="#64748B" strokeWidth="1.4" fill="none" strokeLinecap="round" />
          <path d="M 215,85 C 215,90 220,93 225,93 M 223,90 L 225,93 L 222,96" stroke="#64748B" strokeWidth="1.2" fill="none" strokeLinecap="round" />
          {/* South incoming (x=185, heading North) */}
          <path d="M 185,325 L 185,305 M 181,310 L 185,305 L 189,310" stroke="#64748B" strokeWidth="1.4" fill="none" strokeLinecap="round" />
          <path d="M 185,315 C 185,310 180,307 175,307 M 177,310 L 175,307 L 178,304" stroke="#64748B" strokeWidth="1.2" fill="none" strokeLinecap="round" />
          {/* West incoming (y=185, heading East) */}
          <path d="M 75,185 L 95,185 M 90,181 L 95,185 L 90,189" stroke="#64748B" strokeWidth="1.4" fill="none" strokeLinecap="round" />
          <path d="M 85,185 C 90,185 93,180 93,175 M 90,177 L 93,175 L 96,178" stroke="#64748B" strokeWidth="1.2" fill="none" strokeLinecap="round" />
          {/* East incoming (y=215, heading West) */}
          <path d="M 325,215 L 305,215 M 310,211 L 305,215 L 310,219" stroke="#64748B" strokeWidth="1.4" fill="none" strokeLinecap="round" />
          <path d="M 315,215 C 310,215 307,220 307,225 M 310,223 L 307,225 L 304,222" stroke="#64748B" strokeWidth="1.2" fill="none" strokeLinecap="round" />
        </g>

        {/* Zebra Crosswalks */}
        <line x1="172" y1="162" x2="228" y2="162" stroke="#64748B" strokeWidth="4" strokeDasharray="4 4" opacity="0.6" />
        <line x1="172" y1="238" x2="228" y2="238" stroke="#64748B" strokeWidth="4" strokeDasharray="4 4" opacity="0.6" />
        <line x1="162" y1="172" x2="162" y2="228" stroke="#64748B" strokeWidth="4" strokeDasharray="4 4" opacity="0.6" />
        <line x1="238" y1="172" x2="238" y2="228" stroke="#64748B" strokeWidth="4" strokeDasharray="4 4" opacity="0.6" />

        {/* Solid White Stop Bars on LHD Incoming Halves */}
        <line x1="200" y1="170" x2="230" y2="170" stroke="#F8FAFC" strokeWidth="3" opacity="0.9" />
        <line x1="170" y1="230" x2="200" y2="230" stroke="#F8FAFC" strokeWidth="3" opacity="0.9" />
        <line x1="170" y1="170" x2="170" y2="200" stroke="#F8FAFC" strokeWidth="3" opacity="0.9" />
        <line x1="230" y1="200" x2="230" y2="230" stroke="#F8FAFC" strokeWidth="3" opacity="0.9" />

        {/* Emergency Corridor Overlay */}
        {(emergencyActive || activeScenario === 'emergency_corridor') && (
          <g className="pointer-events-none">
            {(emergencyRoute?.includes('East') || emergencyRoute?.includes('West') || scenarioApproach?.includes('East') || scenarioApproach?.includes('West')) ? (
              <>
                <rect x="0" y="170" width="400" height="60" fill="url(#emergencyWaveGrad)" stroke="#22C55E" strokeWidth="1.5" strokeDasharray="8 4" />
                <line x1="200" y1="170" x2="230" y2="170" stroke="#EF4444" strokeWidth="4" />
                <line x1="170" y1="230" x2="200" y2="230" stroke="#EF4444" strokeWidth="4" />
              </>
            ) : (
              <>
                <rect x="170" y="0" width="60" height="400" fill="url(#emergencyWaveGrad)" stroke="#22C55E" strokeWidth="1.5" strokeDasharray="8 4" />
                <line x1="170" y1="170" x2="170" y2="200" stroke="#EF4444" strokeWidth="4" />
                <line x1="230" y1="200" x2="230" y2="230" stroke="#EF4444" strokeWidth="4" />
              </>
            )}
          </g>
        )}

        {/* Rush Hour Overlay */}
        {activeScenario === 'rush_hour' && (
          <g className="pointer-events-none">
            {scenarioApproach?.toLowerCase().includes('east') || scenarioApproach?.toLowerCase().includes('west') ? (
              <rect x="0" y="170" width="400" height="60" fill="url(#surgeHeatGrad)" stroke="#F59E0B" strokeWidth="1.2" strokeDasharray="6 3" />
            ) : (
              <rect x="170" y="0" width="60" height="400" fill="url(#surgeHeatGrad)" stroke="#F59E0B" strokeWidth="1.2" strokeDasharray="6 3" />
            )}
          </g>
        )}

        {/* Accident Blockage Marker on LHD Incoming Lane */}
        {activeScenario === 'accident_blockage' && (() => {
          const clean = (scenarioApproach || 'North').toLowerCase();
          let ax = 215, ay = 110;
          if (clean.includes('south')) { ax = 185; ay = 290; }
          else if (clean.includes('east')) { ax = 290; ay = 215; }
          else if (clean.includes('west')) { ax = 110; ay = 185; }

          return (
            <g>
              <circle cx={ax} cy={ay} r="18" fill="rgba(239, 68, 68, 0.16)" stroke="#EF4444" strokeWidth="1.2" strokeDasharray="3 2" />
              <rect x={ax - 5.5} y={ay - 9} width="11" height="18" rx="2.5" fill="#7F1D1D" stroke="#EF4444" strokeWidth="1" />
              <rect x={ax - 28} y={ay + 12} width="56" height="12" rx="2.5" fill="#171E28" stroke="#EF4444" strokeWidth="0.8" />
              <text x={ax} y={ay + 20.5} textAnchor="middle" fill="#FCA5A5" fontSize="6" className="font-mono font-bold">
                BLOCKED
              </text>
            </g>
          );
        })()}

        {/* Weather Rain Particles */}
        {activeScenario === 'weather_hazard' && (
          <g opacity="0.45" className="pointer-events-none">
            {[...Array(18)].map((_, idx) => (
              <line
                key={idx}
                x1={15 + ((idx * 23 + simTick * 5) % 370)}
                y1={10 + ((idx * 27 + simTick * 8) % 380)}
                x2={5 + ((idx * 23 + simTick * 5) % 370)}
                y2={28 + ((idx * 27 + simTick * 8) % 380)}
                stroke="#38BDF8"
                strokeWidth="1.4"
                strokeLinecap="round"
              />
            ))}
          </g>
        )}

        {/* Overhead VMS Gantry Banners */}
        <g transform="translate(80, 8)">
          <rect width="240" height="15" rx="3.5" fill="#171E28" stroke="#273242" strokeWidth="0.8" />
          <text x="120" y="10.5" textAnchor="middle" fill="#60A5FA" fontSize="6.5" className="font-mono font-bold">
            {getGantryMessage('North')}
          </text>
        </g>
        <g transform="translate(80, 377)">
          <rect width="240" height="15" rx="3.5" fill="#171E28" stroke="#273242" strokeWidth="0.8" />
          <text x="120" y="10.5" textAnchor="middle" fill="#60A5FA" fontSize="6.5" className="font-mono font-bold">
            {getGantryMessage('South')}
          </text>
        </g>

        <SignalRenderer signals={signals} />

        <circle cx="200" cy="200" r="15" fill="#171E28" stroke="#3B82F6" strokeWidth="1.2" strokeDasharray="3 2" />
        <text x="200" y="203" textAnchor="middle" fill="#60A5FA" fontSize="7" className="font-mono font-bold">
          J1-LHD
        </text>

        <text x="200" y="34" textAnchor="middle" fill="#9CA3AF" fontSize="8.5" className="font-mono font-semibold">NORTH</text>
        <text x="200" y="369" textAnchor="middle" fill="#9CA3AF" fontSize="8.5" className="font-mono font-semibold">SOUTH</text>
        <text x="376" y="203" textAnchor="middle" fill="#9CA3AF" fontSize="8.5" className="font-mono font-semibold">EAST</text>
        <text x="24" y="203" textAnchor="middle" fill="#9CA3AF" fontSize="8.5" className="font-mono font-semibold">WEST</text>

        {displayVehicles.map((veh) => (
          <VehicleRenderer
            key={veh.id}
            vehicle={veh}
            isSelected={selectedVehicleId === veh.id}
            isHovered={hoveredVehicle?.id === veh.id}
            onHover={setHoveredVehicle}
            onLeave={() => setHoveredVehicle(null)}
            onClick={onSelectVehicle}
          />
        ))}
      </svg>

      {hoveredVehicle && (
        <div
          className="absolute z-20 pointer-events-none bg-[#171E28]/95 border border-[#273242] p-2.5 rounded-lg shadow-xl text-xs font-mono text-[#F3F4F6]"
          style={{
            left: `${Math.max(8, Math.min(285, (hoveredVehicle.x / 400) * 100))}%`,
            top: `${Math.max(8, Math.min(285, (hoveredVehicle.y / 400) * 100 - 15))}%`,
          }}
        >
          <div className="flex items-center justify-between border-b border-[#273242] pb-1 mb-1 gap-3">
            <span className="text-[#60A5FA] font-bold">{hoveredVehicle.id}</span>
            <span className={hoveredVehicle.status === 'Queued' ? 'text-[#F59E0B]' : 'text-[#22C55E]'}>
              {hoveredVehicle.status}
            </span>
          </div>
          <div className="space-y-0.5 text-[11px]">
            <div className="flex justify-between gap-3">
              <span className="text-[#9CA3AF]">Type:</span>
              <span className="capitalize">{hoveredVehicle.vehicle_type?.replace('_', ' ')}</span>
            </div>
            <div className="flex justify-between gap-3">
              <span className="text-[#9CA3AF]">Maneuver:</span>
              <span className="text-[#60A5FA]">{hoveredVehicle.maneuver_label}</span>
            </div>
            <div className="flex justify-between gap-3">
              <span className="text-[#9CA3AF]">Speed:</span>
              <span>{hoveredVehicle.speed_kmh} km/h</span>
            </div>
          </div>
        </div>
      )}
    </div>
  );
});
