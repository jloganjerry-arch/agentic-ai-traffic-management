import React, { useState, useEffect, Component, useMemo } from 'react';
import {
  MonitorPlay,
  Box,
  Play,
  Pause,
  FastForward,
  RefreshCw,
  Waves,
  Sun,
  Sunset,
  CloudRain,
  CloudFog,
  Moon,
  Compass,
  CornerUpLeft,
  Map,
  Siren,
} from 'lucide-react';
import { useApproachData } from '../api/queries/useApproachData';
import { useSignalStatus } from '../api/queries/useSignalStatus';
import { useTrafficOverview } from '../api/queries/useTrafficOverview';
import { useGlideSetup } from '../api/queries/useGlideSetup';
import { useSimulationControl } from '../api/queries/useSimulationControl';
import { useSignalsTelemetry } from '../hooks/useSignalsWebSocket';
import { useVehiclesWebSocket } from '../hooks/useVehiclesWebSocket';
import { useScenarioStore } from '../store/scenarioStore';
import { IntersectionRenderer } from '../components/simulation/IntersectionRenderer';
import { Intersection3DRenderer } from '../components/simulation/3d/Intersection3DRenderer';
import { CorridorSyncMap } from '../components/simulation/CorridorSyncMap';
import { VehicleDetailModal } from '../components/simulation/VehicleDetailModal';
import { SectionCard } from '../components/layout/SectionCard';
import { StatusBadge } from '../components/layout/StatusBadge';
import { DEFAULT_NETWORK_META } from '../components/simulation/3d/sumoCoordTransform';
import { soundEffects } from '../theme/soundEffects';

class WebGLBoundary extends Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false };
  }
  static getDerivedStateFromError() {
    return { hasError: true };
  }
  render() {
    if (this.state.hasError) {
      return (
        <div className="h-full w-full flex flex-col items-center justify-center gap-3 text-sm text-[#9CA3AF] p-6 text-center">
          <p>3D WebGL context could not be initialized on this browser.</p>
          <button
            type="button"
            onClick={this.props.onFallback}
            className="px-4 py-2 rounded-lg bg-[#1579E6] text-white text-sm font-medium"
          >
            Switch to 2D View
          </button>
        </div>
      );
    }
    return this.props.children;
  }
}

export function LiveSimulationPage() {
  const [isPlaying, setIsPlaying] = useState(true);
  const [simSpeed, setSimSpeed] = useState(1);
  const [tick, setTick] = useState(0);
  const [selectedVehicle, setSelectedVehicle] = useState(null);
  const [viewMode, setViewMode] = useState('3d'); // '3d' | 'canvas' | 'corridor'
  const [weather, setWeather] = useState('clear'); // 'clear' | 'evening' | 'rain' | 'fog' | 'night'
  const [quality, setQuality] = useState('high'); // 'low' | 'medium' | 'high'
  const [indianFreeLeft, setIndianFreeLeft] = useState(true);
  const [selectedVehicleClass, setSelectedVehicleClass] = useState('all');

  const { data: approachesResponse } = useApproachData();
  const { data: initialSignalsResponse } = useSignalStatus();
  const { data: overviewRest } = useTrafficOverview();
  const { setSignalMode } = useGlideSetup();
  const { data: simControlData, switchConfig, updateControl } = useSimulationControl();

  const initialSignals = initialSignalsResponse?.signals || [];
  const { signals: wsSignals, meta, wsStatus: sigWsStatus } = useSignalsTelemetry(initialSignals);
  const wsVehiclesFrame = useVehiclesWebSocket();

  // Merge ultra-fast /ws/vehicles frames seamlessly over REST fallback
  const approaches =
    wsVehiclesFrame.approaches?.length > 0
      ? wsVehiclesFrame.approaches
      : approachesResponse?.approaches || [];

  const signals =
    wsSignals?.length > 0
      ? wsSignals
      : wsVehiclesFrame.signals?.length > 0
      ? wsVehiclesFrame.signals
      : initialSignals;

  const overview = wsVehiclesFrame.overview || overviewRest;

  const networkMeta =
    wsVehiclesFrame.networkMeta?.center_x !== undefined
      ? wsVehiclesFrame.networkMeta
      : approachesResponse?.network_meta?.center_x !== undefined
      ? approachesResponse.network_meta
      : simControlData?.network_meta?.center_x !== undefined
      ? simControlData.network_meta
      : DEFAULT_NETWORK_META;

  // Use authoritative TraCI vehicle positions directly whenever backend simulation telemetry is online
  const telemetryVehicles = useMemo(() => {
    if (wsVehiclesFrame.source === 'sumo_simulation') {
      return wsVehiclesFrame.vehicles || [];
    }
    if (approachesResponse?.source === 'sumo_simulation') {
      return approachesResponse.vehicles || [];
    }
    return null;
  }, [wsVehiclesFrame.source, wsVehiclesFrame.vehicles, approachesResponse?.source, approachesResponse?.vehicles]);

  const { activeScenario, scenarioApproach, signalMode, setSignalMode: setLocalSignalMode } =
    useScenarioStore();
  const activeSignalMode = overview?.signal_mode || signalMode;

  useEffect(() => {
    if (!isPlaying) return;
    const interval = setInterval(() => {
      setTick((t) => (t + 1) % 10000);
    }, Math.max(12, Math.round(40 / simSpeed)));
    return () => clearInterval(interval);
  }, [isPlaying, simSpeed]);

  const handleModeToggle = (mode) => {
    soundEffects.playClick();
    setLocalSignalMode(mode);
    setSignalMode.mutate(mode);
  };

  const handlePlayToggle = () => {
    soundEffects.playClick();
    const nextPlaying = !isPlaying;
    setIsPlaying(nextPlaying);
    updateControl.mutate({ paused: !nextPlaying });
  };

  const handleSpeedChange = (spd) => {
    soundEffects.playClick();
    setSimSpeed(spd);
    updateControl.mutate({ simSpeed: spd });
  };

  const availableConfigs = simControlData?.available_configs || [];
  const activeConfigId =
    networkMeta?.config_id || simControlData?.active_config_id || 'four_lane_normal_urban';

  const simClockDisplay =
    wsVehiclesFrame.simTimeS || meta.simulationTime || overview?.sim_time_s || null;
  const syncStatusLabel =
    wsVehiclesFrame.wsStatus === 'CONNECTED' ? 'LIVE WS' : sigWsStatus;

  const lightingOptions = [
    { id: 'clear', icon: Sun, label: 'Daylight' },
    { id: 'evening', icon: Sunset, label: 'Evening Golden Hour' },
    { id: 'rain', icon: CloudRain, label: 'Monsoon Rain' },
    { id: 'fog', icon: CloudFog, label: 'Morning Fog' },
    { id: 'night', icon: Moon, label: 'Night' },
  ];

  return (
    <div className="space-y-6">
      <SectionCard
        title="SUMO Indian Smart City Traffic Digital Twin"
        subtitle={`Source: ${overview?.source || 'sumo_simulation'} • Sync: ${syncStatusLabel}${
          simClockDisplay !== null ? ` • Sim Time: ${Number(simClockDisplay).toFixed(1)}s` : ''
        }`}
        icon={viewMode === '3d' ? Box : MonitorPlay}
        action={
          <div className="flex flex-wrap items-center gap-2">
            {/* Indian SUMO Network / Scenario Switcher */}
            {availableConfigs.length > 0 && (
              <div className="flex items-center bg-[#0A1F44] border border-[#1579E6]/45 rounded-lg px-2 py-1 text-xs">
                <Map className="w-3.5 h-3.5 text-[#34DCC7] mr-1.5 shrink-0" />
                <select
                  value={activeConfigId}
                  disabled={switchConfig.isPending}
                  onChange={(e) => {
                    soundEffects.playClick();
                    switchConfig.mutate(e.target.value);
                  }}
                  title="Switch SUMO road layout and Indian traffic demand scenario"
                  className="bg-transparent text-[#E0F2FE] font-medium focus:outline-none cursor-pointer pr-1"
                >
                  {availableConfigs.map((cfg) => (
                    <option key={cfg.config_id} value={cfg.config_id} className="bg-[#0A1F44] text-white">
                      {cfg.label}
                    </option>
                  ))}
                </select>
              </div>
            )}

            {/* 3D / 2D / Corridor Switch */}
            <div className="flex items-center bg-[#0A1F44] p-1 rounded-lg border border-[#1579E6]/40 text-xs sm:text-sm">
              <button
                type="button"
                onClick={() => {
                  soundEffects.playClick();
                  setViewMode('3d');
                }}
                className={`px-2.5 py-1 rounded-md flex items-center gap-1.5 transition-colors ${
                  viewMode === '3d'
                    ? 'bg-[#1579E6]/30 text-[#5BAFF9] border border-[#5BAFF9]/50'
                    : 'text-[#94A3B8] hover:text-white'
                }`}
              >
                <Box className="w-4 h-4" />
                <span>3D View</span>
              </button>
              <button
                type="button"
                onClick={() => {
                  soundEffects.playClick();
                  setViewMode('canvas');
                }}
                className={`px-2.5 py-1 rounded-md flex items-center gap-1.5 transition-colors ${
                  viewMode === 'canvas'
                    ? 'bg-[#1579E6]/30 text-[#5BAFF9] border border-[#5BAFF9]/50'
                    : 'text-[#94A3B8] hover:text-white'
                }`}
              >
                <MonitorPlay className="w-4 h-4" />
                <span>2D View</span>
              </button>
              <button
                type="button"
                onClick={() => {
                  soundEffects.playClick();
                  setViewMode('corridor');
                }}
                className={`px-2.5 py-1 rounded-md flex items-center gap-1.5 transition-colors ${
                  viewMode === 'corridor'
                    ? 'bg-[#1579E6]/30 text-[#5BAFF9] border border-[#5BAFF9]/50'
                    : 'text-[#94A3B8] hover:text-white'
                }`}
              >
                <Waves className="w-4 h-4" />
                <span>Corridor</span>
              </button>
            </div>

            {/* Indian Free-Left Rule Toggle */}
            <button
              type="button"
              onClick={() => {
                soundEffects.playClick();
                setIndianFreeLeft((v) => !v);
              }}
              title="Toggle Indian Free-Left Turn rule (active in 2-Phase mode)"
              className={`px-3 py-1.5 rounded-lg border text-xs sm:text-sm font-medium flex items-center gap-1.5 transition-colors ${
                indianFreeLeft && activeSignalMode !== 'one_by_one'
                  ? 'bg-[#00B3A6]/15 text-[#34DCC7] border-[#00B3A6]/45'
                  : 'bg-[#0A1F44] text-[#94A3B8] border-[#1579E6]/35'
              }`}
            >
              <CornerUpLeft className="w-4 h-4" />
              <span>
                Free-Left: {activeSignalMode === 'one_by_one' ? 'Protected' : indianFreeLeft ? 'ON' : 'OFF'}
              </span>
            </button>

            {/* Environment Time-of-Day & Weather Lighting */}
            <div className="hidden sm:flex items-center bg-[#0A1F44] p-1 rounded-lg border border-[#1579E6]/40 gap-0.5">
              {lightingOptions.map(({ id, icon: WIcon, label }) => (
                <button
                  key={id}
                  type="button"
                  onClick={() => {
                    soundEffects.playClick();
                    setWeather(id);
                  }}
                  title={`Environment: ${label}`}
                  className={`p-1.5 rounded-md transition-colors ${
                    weather === id
                      ? 'bg-[#1579E6]/35 text-[#5BAFF9]'
                      : 'text-[#64748B] hover:text-[#CBD5E1]'
                  }`}
                >
                  <WIcon className="w-4 h-4" />
                </button>
              ))}
            </div>

            {/* Signal Phasing Mode */}
            <div className="flex items-center bg-[#0A1F44] p-1 rounded-lg border border-[#1579E6]/40 text-xs sm:text-sm font-mono">
              <button
                type="button"
                onClick={() => handleModeToggle('paired_corridor')}
                className={`px-2.5 py-1 rounded-md transition-colors ${
                  activeSignalMode !== 'one_by_one'
                    ? 'bg-[#1579E6]/30 text-[#5BAFF9] border border-[#5BAFF9]/45'
                    : 'text-[#94A3B8] hover:text-white'
                }`}
              >
                2-Phase
              </button>
              <button
                type="button"
                onClick={() => handleModeToggle('one_by_one')}
                className={`px-2.5 py-1 rounded-md transition-colors ${
                  activeSignalMode === 'one_by_one'
                    ? 'bg-[#1579E6]/30 text-[#5BAFF9] border border-[#5BAFF9]/45'
                    : 'text-[#94A3B8] hover:text-white'
                }`}
              >
                4-Phase
              </button>
            </div>

            {/* Playback & TraCI Speed Controls */}
            <div className="flex items-center bg-[#0A1F44] p-1 rounded-lg border border-[#1579E6]/40 gap-1 text-xs sm:text-sm font-mono">
              <button
                type="button"
                onClick={handlePlayToggle}
                className="p-1.5 rounded-md hover:bg-[#1579E6]/25 text-[#5BAFF9] transition-colors"
                title={isPlaying ? 'Pause SUMO Simulation' : 'Resume SUMO Simulation'}
              >
                {isPlaying ? <Pause className="w-4 h-4" /> : <Play className="w-4 h-4" />}
              </button>
              <button
                type="button"
                onClick={() =>
                  handleSpeedChange(simSpeed === 0.5 ? 1 : simSpeed === 1 ? 2 : simSpeed === 2 ? 4 : 0.5)
                }
                className="px-2.5 py-1 rounded-md bg-[#0F2952] text-[#E0F2FE] hover:text-white flex items-center gap-1"
                title="Adjust SUMO simulation step speed"
              >
                <FastForward className="w-3.5 h-3.5 text-[#34DCC7]" />
                <span>{simSpeed}x</span>
              </button>
              <button
                type="button"
                onClick={() => {
                  soundEffects.playClick();
                  setTick(0);
                  setIsPlaying(true);
                  updateControl.mutate({ paused: false, simSpeed: 1 });
                  setSimSpeed(1);
                }}
                className="p-1.5 rounded-md hover:bg-[#1579E6]/25 text-[#94A3B8] hover:text-white transition-colors"
                title="Reset simulation pace to 1x"
              >
                <RefreshCw className="w-4 h-4" />
              </button>
            </div>
          </div>
        }
      >
        <div className="space-y-4">
          {/* Glacier Blue + Tropical Aqua Real-Time Metrics Banner */}
          <div className="grid grid-cols-2 sm:grid-cols-5 gap-3 bg-gradient-to-r from-[#0A1F44] via-[#0E2754] to-[#0A1F44] border border-[#1579E6]/35 rounded-xl p-3.5 text-sm shadow-inner">
            <div>
              <span className="text-[#93C5FD] block text-xs">Active Phase</span>
              <span className="font-mono font-bold text-base text-white">
                {overview?.current_signal_phase || '—'}
              </span>
            </div>
            <div>
              <span className="text-[#93C5FD] block text-xs">Active Vehicles</span>
              <span className="font-mono font-bold text-base text-[#34DCC7]">
                {overview?.total_vehicle_count ?? '—'} veh
              </span>
            </div>
            <div>
              <span className="text-[#93C5FD] block text-xs">Average Speed</span>
              <span className="font-mono font-bold text-base text-[#5BAFF9]">
                {overview?.avg_speed_kmh ?? '—'} km/h
              </span>
            </div>
            <div>
              <span className="text-[#93C5FD] block text-xs">Estimated Queue</span>
              <span className="font-mono font-bold text-base text-[#F59E0B]">
                {overview?.total_queue_length_m ?? '—'} m
              </span>
            </div>
            <div className="col-span-2 sm:col-span-1 flex items-center justify-between sm:block">
              <span className="text-[#93C5FD] block text-xs">Emergency / LOS</span>
              <div className="flex items-center gap-2 mt-0.5">
                <span className="font-mono font-bold text-sm text-white">
                  LOS {overview?.level_of_service || '—'}
                </span>
                {(overview?.emergency_vehicle_count || 0) > 0 && (
                  <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded bg-[#EF4444]/20 border border-[#EF4444] text-[11px] font-mono text-[#FCA5A5] animate-pulse">
                    <Siren className="w-3 h-3" />
                    {overview.emergency_vehicle_count} EMG
                  </span>
                )}
              </div>
            </div>
          </div>

          {viewMode === '3d' ? (
            <div className="h-[580px] w-full rounded-xl relative overflow-hidden border border-[#1579E6]/40 bg-[#B8DCF8] shadow-xl">
              <WebGLBoundary onFallback={() => setViewMode('canvas')}>
                <Intersection3DRenderer
                  telemetryVehicles={telemetryVehicles}
                  networkMeta={networkMeta}
                  approaches={approaches}
                  signals={signals}
                  simTick={tick}
                  onSelectVehicle={setSelectedVehicle}
                  selectedVehicleId={selectedVehicle?.id}
                  activeScenario={overview?.active_scenario || activeScenario || 'normal'}
                  scenarioApproach={scenarioApproach || 'North'}
                  weather={weather}
                  indianFreeLeft={indianFreeLeft}
                  isPlaying={isPlaying}
                  onTogglePlay={handlePlayToggle}
                  simSpeed={simSpeed}
                  onSpeedChange={handleSpeedChange}
                  selectedVehicleClass={selectedVehicleClass}
                  onSelectVehicleClass={(cls) => {
                    soundEffects.playClick();
                    setSelectedVehicleClass(cls);
                  }}
                  quality={quality}
                  onQualityChange={(q) => {
                    soundEffects.playClick();
                    setQuality(q);
                  }}
                />
              </WebGLBoundary>
            </div>
          ) : viewMode === 'canvas' ? (
            <div className="h-[460px] w-full rounded-xl relative overflow-hidden flex items-center justify-center border border-[#1579E6]/40 bg-[#0B0F14]">
              {weather !== 'clear' && (
                <div className="absolute top-3 left-3 z-20 text-xs font-mono bg-[#0A1F44]/90 text-[#5BAFF9] px-3 py-1 rounded-md border border-[#1579E6]/40">
                  Display Overlay: {weather.toUpperCase()}
                </div>
              )}
              <IntersectionRenderer
                telemetryVehicles={telemetryVehicles}
                networkMeta={networkMeta}
                approaches={approaches}
                signals={signals}
                simTick={tick}
                onSelectVehicle={setSelectedVehicle}
                selectedVehicleId={selectedVehicle?.id}
                activeScenario={overview?.active_scenario || activeScenario || 'normal'}
                scenarioApproach={scenarioApproach || 'North'}
                indianFreeLeft={indianFreeLeft}
                selectedVehicleClass={selectedVehicleClass}
              />
            </div>
          ) : (
            <CorridorSyncMap overview={overview} approaches={approaches} signals={signals} />
          )}
        </div>
      </SectionCard>

      <SectionCard
        title="Approach Traffic & Signal Conditions (N / S / E / W)"
        subtitle="Real-time SUMO lane telemetry paired with backend signal state and remaining phase time"
        icon={Compass}
      >
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {['North', 'South', 'East', 'West'].map((dir) => {
            const app = approaches.find((a) =>
              a.approach?.toLowerCase().includes(dir.toLowerCase())
            );
            const sig = signals.find(
              (s) => s.direction?.toLowerCase() === dir.toLowerCase()
            );
            const sigState = (sig?.state || '—').toUpperCase();
            const sigRem = sig?.remaining_time ?? sig?.timer_remaining;
            const sigVariant =
              sigState === 'GREEN'
                ? 'success'
                : sigState === 'YELLOW'
                ? 'warning'
                : sigState === 'RED'
                ? 'danger'
                : 'neutral';

            const queueVal = Number(app?.queue_len ?? 0);
            const loadPct = Math.min(100, Math.round((queueVal / 65) * 100));
            const loadColor =
              loadPct >= 65 ? 'bg-[#EF4444]' : loadPct >= 30 ? 'bg-[#F59E0B]' : 'bg-[#00B3A6]';

            return (
              <div
                key={dir}
                className="bg-[#0D192E] border border-[#1579E6]/30 rounded-xl p-4 space-y-3"
              >
                <div className="flex items-center justify-between">
                  <div>
                    <h3 className="text-base font-semibold text-white">{dir} Approach</h3>
                    <span className="text-xs text-[#93C5FD]">
                      Condition: {app?.status || '—'}
                    </span>
                  </div>
                  <StatusBadge variant={sigVariant} dot>
                    {sigState} {sigRem !== undefined ? `${sigRem}s` : ''}
                  </StatusBadge>
                </div>

                {/* Live Queue Congestion Indicator Bar */}
                <div className="space-y-1">
                  <div className="flex justify-between text-[11px] font-mono text-[#94A3B8]">
                    <span>Queue Pressure</span>
                    <span>{loadPct}%</span>
                  </div>
                  <div className="w-full h-1.5 rounded-full bg-[#081224] overflow-hidden">
                    <div
                      className={`h-full rounded-full transition-all duration-500 ${loadColor}`}
                      style={{ width: `${Math.max(4, loadPct)}%` }}
                    />
                  </div>
                </div>

                <div className="grid grid-cols-2 gap-2.5 text-sm">
                  <div className="bg-[#091326] p-2.5 rounded-lg border border-[#1579E6]/25">
                    <span className="text-xs text-[#93C5FD] block">Vehicles</span>
                    <span className="font-mono font-semibold text-white">
                      {app?.vehicle_count ?? '—'}
                    </span>
                  </div>
                  <div className="bg-[#091326] p-2.5 rounded-lg border border-[#1579E6]/25">
                    <span className="text-xs text-[#93C5FD] block">Avg Speed</span>
                    <span className="font-mono font-semibold text-[#5BAFF9]">
                      {app?.avg_speed ?? '—'} km/h
                    </span>
                  </div>
                  <div className="bg-[#091326] p-2.5 rounded-lg border border-[#1579E6]/25">
                    <span className="text-xs text-[#93C5FD] block">Queue</span>
                    <span className="font-mono font-semibold text-[#F59E0B]">
                      {app?.queue_len ?? '—'} m
                    </span>
                  </div>
                  <div className="bg-[#091326] p-2.5 rounded-lg border border-[#1579E6]/25">
                    <span className="text-xs text-[#93C5FD] block">Density</span>
                    <span className="font-mono font-semibold text-[#34DCC7]">
                      {app?.density ?? '—'} v/km
                    </span>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      </SectionCard>

      {selectedVehicle && (
        <VehicleDetailModal
          vehicle={selectedVehicle}
          onClose={() => setSelectedVehicle(null)}
        />
      )}
    </div>
  );
}
