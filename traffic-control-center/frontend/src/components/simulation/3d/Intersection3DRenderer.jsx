import React, { useState, useRef, useEffect, useCallback, useMemo } from 'react';
import { Canvas, useFrame } from '@react-three/fiber';
import { OrbitControls, PerspectiveCamera } from '@react-three/drei';
import {
  Play,
  Pause,
  Car,
  Bike,
  Bus,
  Truck,
  Layers,
  Video,
  X,
  Info,
  RotateCcw,
  SlidersHorizontal,
  ShieldAlert,
} from 'lucide-react';
import * as THREE from 'three';
import { useIntersectionSimulation } from '../useIntersectionSimulation';
import { RoadEnvironment3D } from './RoadEnvironment3D';
import { SignalPole3D } from './SignalPole3D';
import { VehicleMesh3D } from './VehicleMesh3D';
import { WeatherEffects3D } from './WeatherEffects3D';
import {
  DEFAULT_NETWORK_META,
  VEHICLE_CLASS_SPECS,
  normalizeVehicleType,
} from './sumoCoordTransform';

const CAMERA_PRESETS = {
  isometric: { label: 'Isometric', pos: [44, 36, 44], target: [0, 0, 0] },
  top: { label: 'Top-Down', pos: [0, 78, 0.01], target: [0, 0, 0] },
  street: { label: 'Street-Level', pos: [14, 5.2, 26], target: [0, 1.8, -6] },
  free: { label: 'Free Camera', pos: [34, 24, 34], target: [0, 0, 0] },
  follow: { label: 'Follow Vehicle', pos: [16, 10, 16], target: [0, 0, 0] },
};

const VEHICLE_SELECTOR_OPTIONS = [
  { id: 'all', label: 'All Fleet', icon: Layers, matches: () => true },
  {
    id: 'two_wheeler',
    label: '2W',
    icon: Bike,
    matches: (t) => t === 'motorcycle' || t === 'scooter',
  },
  {
    id: 'auto_rickshaw',
    label: 'Auto',
    icon: Car,
    matches: (t) => t === 'auto_rickshaw',
  },
  {
    id: 'four_wheeler',
    label: 'Car / SUV',
    icon: Car,
    matches: (t) => t === 'hatchback' || t === 'sedan' || t === 'suv',
  },
  {
    id: 'heavy',
    label: 'Bus / Truck',
    icon: Bus,
    matches: (t) => t === 'bus' || t === 'truck',
  },
];

const SPEED_OPTIONS = [0.5, 1, 2, 4];
const QUALITY_OPTIONS = [
  { id: 'low', label: 'Low' },
  { id: 'medium', label: 'Med' },
  { id: 'high', label: 'High' },
];

/**
 * Smoothly transitions camera between presets and tracks a selected vehicle in 'follow' mode
 * without locking out user mouse drag/orbit.
 */
function CameraRigController({
  cameraPreset,
  transitionRef,
  followTargetRef,
  isFollowing,
  controlsRef,
  cameraRef,
}) {
  useFrame((_, delta) => {
    const cam = cameraRef.current;
    const ctrl = controlsRef.current;
    if (!cam || !ctrl) return;

    // 1. Follow Vehicle locked smooth pursuit
    if (cameraPreset === 'follow' && isFollowing && followTargetRef.current) {
      const { x, z, rotY } = followTargetRef.current;
      const alpha = Math.min(1, delta * 6.0);
      const desiredTarget = new THREE.Vector3(x, 1.2, z);
      ctrl.target.lerp(desiredTarget, alpha);

      const behindX = x + Math.sin(rotY) * 14.5;
      const behindZ = z + Math.cos(rotY) * 14.5;
      const desiredCamPos = new THREE.Vector3(behindX, 7.2, behindZ);
      cam.position.lerp(desiredCamPos, alpha * 0.8);
      ctrl.update();
      return;
    }

    // 2. Smooth Ease-Out Preset Transition (yields immediately once arrived or user interacts)
    if (transitionRef.current?.active) {
      const { goalPos, goalTarget } = transitionRef.current;
      const alpha = Math.min(1, delta * 5.2);
      cam.position.lerp(goalPos, alpha);
      ctrl.target.lerp(goalTarget, alpha);
      ctrl.update();

      if (
        cam.position.distanceTo(goalPos) < 0.25 &&
        ctrl.target.distanceTo(goalTarget) < 0.15
      ) {
        cam.position.copy(goalPos);
        ctrl.target.copy(goalTarget);
        ctrl.update();
        transitionRef.current.active = false;
      }
    }
  });
  return null;
}

export function Intersection3DRenderer({
  telemetryVehicles = null,
  networkMeta = DEFAULT_NETWORK_META,
  approaches = [],
  signals = [],
  simTick = 0,
  onSelectVehicle,
  selectedVehicleId,
  activeScenario = 'normal',
  scenarioApproach = 'North',
  weather = 'clear',
  indianFreeLeft = true,
  isPlaying = true,
  onTogglePlay,
  simSpeed = 1,
  onSpeedChange,
  selectedVehicleClass = 'all',
  onSelectVehicleClass,
  quality = 'high',
  onQualityChange,
}) {
  const [hoveredVehicle, setHoveredVehicle] = useState(null);
  const [focusedVehicleId, setFocusedVehicleId] = useState(null);
  const [cameraPreset, setCameraPreset] = useState('isometric');

  const controlsRef = useRef();
  const cameraRef = useRef();
  const followTargetRef = useRef(null);
  const transitionRef = useRef({
    active: false,
    goalPos: new THREE.Vector3(...CAMERA_PRESETS.isometric.pos),
    goalTarget: new THREE.Vector3(...CAMERA_PRESETS.isometric.target),
  });

  const effectiveSelectedId = selectedVehicleId || focusedVehicleId;

  const {
    vehicles,
    fleetCounts,
    isLiveSumoTelemetry,
    emergencyActive,
    emergencyRoute,
  } = useIntersectionSimulation({
    telemetryVehicles,
    approaches,
    signals,
    simTick,
    selectedVehicleId: effectiveSelectedId,
    hoveredVehicleId: hoveredVehicle?.id,
    activeScenario,
    scenarioApproach,
    indianFreeLeft,
    selectedVehicleClass,
  });

  const handleCameraPreset = useCallback((key) => {
    setCameraPreset(key);
    if (key !== 'follow') {
      const preset = CAMERA_PRESETS[key];
      if (preset) {
        transitionRef.current = {
          active: true,
          goalPos: new THREE.Vector3(...preset.pos),
          goalTarget: new THREE.Vector3(...preset.target),
        };
      }
    } else {
      transitionRef.current.active = false;
    }
  }, []);

  // Auto-select matching vehicle when filter pill changes
  useEffect(() => {
    if (selectedVehicleClass === 'all') {
      setFocusedVehicleId(null);
      if (cameraPreset === 'follow') {
        handleCameraPreset('isometric');
      }
      return;
    }
    const filterDef = VEHICLE_SELECTOR_OPTIONS.find((o) => o.id === selectedVehicleClass);
    const match = vehicles.find((v) =>
      filterDef ? filterDef.matches(normalizeVehicleType(v.vehicle_type)) : false
    );
    if (match) {
      setFocusedVehicleId(match.id);
    }
  }, [selectedVehicleClass]);

  const activeVehicle = useMemo(
    () => vehicles.find((v) => v.id === effectiveSelectedId) || hoveredVehicle || null,
    [vehicles, effectiveSelectedId, hoveredVehicle]
  );

  const handleReportPos = useCallback((x, z, rotY) => {
    followTargetRef.current = { x, z, rotY };
  }, []);

  const handleVehicleClick = useCallback(
    (veh) => {
      setFocusedVehicleId(veh.id);
      if (onSelectVehicle) onSelectVehicle(veh);
    },
    [onSelectVehicle]
  );

  const activeSpec =
    activeVehicle && VEHICLE_CLASS_SPECS[normalizeVehicleType(activeVehicle.vehicle_type)];

  const isLefthand = Boolean(networkMeta?.is_lefthand ?? true);
  const lanesCount = Number(networkMeta?.lanes_per_direction ?? 2) * 2;
  const dprRange = quality === 'low' ? [1, 1] : quality === 'medium' ? [1, 1.5] : [1, 2];

  return (
    <div className="relative w-full h-full rounded-xl overflow-hidden bg-[#B8DCF8] select-none">
      {/* TOP-LEFT HUD: Indian Fleet Breakdown & Network Geometry */}
      <div className="absolute top-3 left-3 z-20 flex flex-wrap items-center gap-2 max-w-[65%]">
        <div className="bg-[#0A1F44]/90 backdrop-blur-md border border-[#1579E6]/40 rounded-lg px-3 py-1.5 flex flex-wrap items-center gap-2.5 text-xs font-mono shadow-lg">
          <span className="text-[#34DCC7] font-bold flex items-center gap-1.5">
            <span className="w-2 h-2 rounded-full bg-[#00B3A6] animate-pulse" />
            {isLefthand ? `INDIAN LHD • ${lanesCount}-LANE` : `RHD • ${lanesCount}-LANE`}
          </span>
          <span className="text-[#5BAFF9]/40">|</span>
          <span className="text-[#E0F2FE]">2W: {fleetCounts.two_wheeler}</span>
          <span className="text-[#FDE047]">Auto: {fleetCounts.auto}</span>
          <span className="text-[#BAE6FD]">Car/SUV: {fleetCounts.four_wheeler}</span>
          <span className="text-[#E2E8F0]">Heavy: {fleetCounts.heavy}</span>
          {fleetCounts.emergency > 0 && (
            <span className="text-[#FCA5A5] font-bold flex items-center gap-1">
              <ShieldAlert className="w-3.5 h-3.5 text-[#EF4444]" />
              Emg: {fleetCounts.emergency}
            </span>
          )}
          <span className="hidden sm:inline text-[10px] px-1.5 py-0.5 rounded bg-[#1579E6]/25 text-[#5BAFF9] border border-[#5BAFF9]/30">
            {isLiveSumoTelemetry ? 'TRACI SYNC' : 'STANDBY'}
          </span>
        </div>
      </div>

      {/* TOP-RIGHT HUD: 5-Mode Camera Switcher + Reset */}
      <div className="absolute top-3 right-3 z-20 flex flex-wrap items-center gap-1 bg-[#0A1F44]/90 backdrop-blur-md border border-[#1579E6]/40 p-1 rounded-lg text-xs shadow-lg">
        {Object.entries(CAMERA_PRESETS).map(([key, cfg]) => {
          const disabled = key === 'follow' && !effectiveSelectedId;
          return (
            <button
              key={key}
              type="button"
              disabled={disabled}
              onClick={() => handleCameraPreset(key)}
              title={
                disabled
                  ? 'Click any vehicle in the junction to follow it'
                  : `Switch camera to ${cfg.label}`
              }
              className={`px-2.5 py-1 rounded-md flex items-center gap-1 transition-all ${
                cameraPreset === key
                  ? 'bg-[#1579E6]/35 text-[#E0F2FE] border border-[#5BAFF9]/60 font-semibold'
                  : disabled
                  ? 'text-[#64748B] cursor-not-allowed'
                  : 'text-[#93C5FD] hover:text-white hover:bg-[#1579E6]/15'
              }`}
            >
              {key === 'follow' && <Video className="w-3.5 h-3.5 text-[#34DCC7]" />}
              <span>{cfg.label}</span>
            </button>
          );
        })}
        <button
          type="button"
          onClick={() => handleCameraPreset('isometric')}
          title="Recenter camera on junction"
          className="p-1.5 rounded-md text-[#93C5FD] hover:text-white hover:bg-[#1579E6]/20 transition-colors"
        >
          <RotateCcw className="w-3.5 h-3.5" />
        </button>
      </div>

      {/* BOTTOM-CENTER HUD: Fleet Class Filter, Play/Pause, SUMO Speed & Render Quality */}
      <div className="absolute bottom-3 left-1/2 -translate-x-1/2 z-20 flex flex-wrap items-center justify-center gap-2 bg-[#0A1F44]/92 backdrop-blur-md border border-[#1579E6]/40 rounded-xl p-1.5 shadow-2xl max-w-[96%]">
        <div className="flex items-center gap-1">
          {VEHICLE_SELECTOR_OPTIONS.map((opt) => {
            const Icon = opt.icon;
            const active = selectedVehicleClass === opt.id;
            return (
              <button
                key={opt.id}
                type="button"
                onClick={() => onSelectVehicleClass && onSelectVehicleClass(opt.id)}
                className={`px-2.5 py-1.5 rounded-lg text-xs font-medium flex items-center gap-1.5 transition-all whitespace-nowrap ${
                  active
                    ? 'bg-[#00B3A6]/25 text-[#34DCC7] border border-[#00B3A6]/60'
                    : 'text-[#CBD5E1] hover:text-white hover:bg-[#1579E6]/20'
                }`}
              >
                <Icon className="w-3.5 h-3.5" />
                <span>{opt.label}</span>
              </button>
            );
          })}
        </div>

        <div className="hidden sm:block h-5 w-px bg-[#1579E6]/35" />

        {onTogglePlay && (
          <button
            type="button"
            onClick={onTogglePlay}
            className="px-2.5 py-1.5 rounded-lg bg-[#0F2952] hover:bg-[#1579E6]/30 border border-[#5BAFF9]/30 text-xs font-medium text-white flex items-center gap-1.5 transition-colors"
          >
            {isPlaying ? (
              <>
                <Pause className="w-3.5 h-3.5 text-[#5BAFF9]" />
                <span>Pause</span>
              </>
            ) : (
              <>
                <Play className="w-3.5 h-3.5 text-[#34DCC7]" />
                <span>Play</span>
              </>
            )}
          </button>
        )}

        {onSpeedChange && (
          <div className="flex items-center bg-[#081734] border border-[#1579E6]/30 rounded-lg p-0.5 text-xs font-mono">
            {SPEED_OPTIONS.map((spd) => (
              <button
                key={spd}
                type="button"
                onClick={() => onSpeedChange(spd)}
                className={`px-2 py-1 rounded-md transition-colors ${
                  simSpeed === spd
                    ? 'bg-[#1579E6]/35 text-[#5BAFF9] font-semibold'
                    : 'text-[#94A3B8] hover:text-white'
                }`}
              >
                {spd}x
              </button>
            ))}
          </div>
        )}

        {onQualityChange && (
          <div
            className="hidden md:flex items-center bg-[#081734] border border-[#1579E6]/30 rounded-lg p-0.5 text-[11px] font-mono gap-0.5"
            title="3D Graphics Quality Preset"
          >
            <SlidersHorizontal className="w-3 h-3 text-[#34DCC7] mx-1.5" />
            {QUALITY_OPTIONS.map((q) => (
              <button
                key={q.id}
                type="button"
                onClick={() => onQualityChange(q.id)}
                className={`px-2 py-0.5 rounded transition-colors ${
                  quality === q.id
                    ? 'bg-[#00B3A6]/30 text-[#34DCC7] font-semibold'
                    : 'text-[#94A3B8] hover:text-white'
                }`}
              >
                {q.label}
              </button>
            ))}
          </div>
        )}
      </div>

      {/* RIGHT FLOATING VEHICLE TELEMETRY CARD */}
      {activeVehicle && (
        <div className="hidden md:block absolute top-14 right-3 z-20 w-64 bg-[#0A1F44]/95 backdrop-blur-md border border-[#1579E6]/50 rounded-xl p-3.5 shadow-2xl text-xs space-y-2.5 text-[#F8FAFC]">
          <div className="flex items-center justify-between border-b border-[#1579E6]/30 pb-2">
            <div>
              <div className="font-mono font-semibold text-[#5BAFF9]">{activeVehicle.id}</div>
              <div className="text-[11px] text-[#94A3B8] capitalize">
                {(activeSpec?.label || activeVehicle.vehicle_type || '').replace('_', ' ')} • {activeVehicle.direction}
              </div>
            </div>
            {focusedVehicleId === activeVehicle.id && (
              <button
                type="button"
                onClick={() => {
                  setFocusedVehicleId(null);
                  if (cameraPreset === 'follow') handleCameraPreset('isometric');
                }}
                className="p-1 rounded hover:bg-[#1579E6]/25 text-[#94A3B8] hover:text-white"
                title="Clear selection"
              >
                <X className="w-3.5 h-3.5" />
              </button>
            )}
          </div>

          <div className="grid grid-cols-2 gap-2 font-mono">
            <div className="bg-[#081734] p-2 rounded border border-[#1579E6]/30">
              <span className="text-[10px] text-[#94A3B8] block">Speed</span>
              <span className="text-sm font-semibold text-white">
                {activeVehicle.speed_kmh} km/h
              </span>
            </div>
            <div className="bg-[#081734] p-2 rounded border border-[#1579E6]/30">
              <span className="text-[10px] text-[#94A3B8] block">Status</span>
              <span
                className={`text-sm font-semibold ${
                  activeVehicle.status === 'Queued' ? 'text-[#F59E0B]' : 'text-[#34DCC7]'
                }`}
              >
                {activeVehicle.status}
              </span>
            </div>
          </div>

          <div className="text-[11px] space-y-1 text-[#CBD5E1]">
            <div className="flex justify-between">
              <span>Lane:</span>
              <span className="font-mono text-[#5BAFF9]">{activeVehicle.lane_id || '—'}</span>
            </div>
            <div className="flex justify-between">
              <span>Movement:</span>
              <span className="font-mono text-white">{activeVehicle.maneuver_label}</span>
            </div>
            <div className="flex justify-between">
              <span>Wait Time:</span>
              <span className="font-mono text-[#FDE047]">{activeVehicle.waiting_time_s ?? 0} s</span>
            </div>
          </div>

          <div className="flex items-center gap-2 pt-1">
            <button
              type="button"
              onClick={() =>
                handleCameraPreset(cameraPreset === 'follow' ? 'isometric' : 'follow')
              }
              className={`flex-1 py-1.5 rounded-lg border text-xs font-medium flex items-center justify-center gap-1 transition-colors ${
                cameraPreset === 'follow'
                  ? 'bg-[#00B3A6]/30 border-[#00B3A6] text-[#34DCC7]'
                  : 'bg-[#081734] border-[#1579E6]/40 text-[#E2E8F0] hover:bg-[#1579E6]/25'
              }`}
            >
              <Video className="w-3.5 h-3.5" />
              <span>{cameraPreset === 'follow' ? 'Unfollow' : 'Follow'}</span>
            </button>

            {onSelectVehicle && (
              <button
                type="button"
                onClick={() => onSelectVehicle(activeVehicle)}
                className="flex-1 py-1.5 rounded-lg bg-[#081734] hover:bg-[#1579E6]/25 border border-[#1579E6]/40 text-xs font-medium text-[#E2E8F0] flex items-center justify-center gap-1 transition-colors"
              >
                <Info className="w-3.5 h-3.5 text-[#5BAFF9]" />
                <span>Details</span>
              </button>
            )}
          </div>
        </div>
      )}

      <Canvas shadows={quality !== 'low'} dpr={dprRange}>
        <PerspectiveCamera
          ref={cameraRef}
          makeDefault
          position={CAMERA_PRESETS.isometric.pos}
          fov={42}
          near={0.4}
          far={420}
        />
        <OrbitControls
          ref={controlsRef}
          enableDamping
          dampingFactor={0.08}
          maxPolarAngle={Math.PI / 2 - 0.06}
          minDistance={7}
          maxDistance={135}
          onStart={() => {
            // Cancel preset animation smoothly the moment user grabs camera
            transitionRef.current.active = false;
          }}
        />

        <CameraRigController
          cameraPreset={cameraPreset}
          transitionRef={transitionRef}
          followTargetRef={followTargetRef}
          isFollowing={Boolean(effectiveSelectedId)}
          controlsRef={controlsRef}
          cameraRef={cameraRef}
        />

        <WeatherEffects3D
          weather={weather}
          activeScenario={activeScenario}
          quality={quality}
        />

        <RoadEnvironment3D
          networkMeta={networkMeta}
          activeScenario={activeScenario}
          scenarioApproach={scenarioApproach}
          emergencyActive={emergencyActive}
          emergencyRoute={emergencyRoute}
          weather={weather}
          quality={quality}
        />

        <SignalPole3D signals={signals} networkMeta={networkMeta} quality={quality} />

        {vehicles.map((veh) => {
          const filterDef = VEHICLE_SELECTOR_OPTIONS.find((o) => o.id === selectedVehicleClass);
          const vType = normalizeVehicleType(veh.vehicle_type);
          const isDimmed =
            selectedVehicleClass !== 'all' &&
            Boolean(filterDef && !filterDef.matches(vType));

          return (
            <VehicleMesh3D
              key={veh.id}
              vehicle={veh}
              networkMeta={networkMeta}
              isSelected={effectiveSelectedId === veh.id}
              isHovered={hoveredVehicle?.id === veh.id}
              isDimmed={isDimmed}
              isNight={weather === 'night'}
              quality={quality}
              onHover={setHoveredVehicle}
              onLeave={() => setHoveredVehicle(null)}
              onClick={handleVehicleClick}
              onPositionReport={handleReportPos}
            />
          );
        })}
      </Canvas>
    </div>
  );
}
