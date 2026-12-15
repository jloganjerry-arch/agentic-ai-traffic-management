import React from 'react';
import {
  Car,
  Activity,
  Clock,
  Layers,
  TrafficCone,
  Server,
  Cpu,
  ArrowRight,
  Radio,
} from 'lucide-react';
import { useTrafficOverview } from '../api/queries/useTrafficOverview';
import { useDatasetPreview } from '../api/queries/useDatasetPreview';
import { useSignalStatus } from '../api/queries/useSignalStatus';
import { useAgentStatus } from '../api/queries/useAgentStatus';
import { useHardwareStatus } from '../api/queries/useHardwareStatus';
import { useSystemHealth } from '../api/queries/useSystemHealth';
import { useSignalsTelemetry } from '../hooks/useSignalsWebSocket';
import { useConnectionStore } from '../store/connectionStore';
import { useUIStore } from '../store/uiStore';
import { KpiCard } from '../components/layout/KpiCard';
import { SectionCard } from '../components/layout/SectionCard';
import { StatusBadge } from '../components/layout/StatusBadge';

export function OverviewPage() {
  const { data: overview } = useTrafficOverview();
  const { data: dataset } = useDatasetPreview();
  const { data: signalResponse } = useSignalStatus();
  const { data: agentResponse } = useAgentStatus();
  const { data: hardware } = useHardwareStatus();
  const { data: systemHealth } = useSystemHealth();

  const { fastApiStatus, sumoStatus } = useConnectionStore();
  const setActiveWorkspace = useUIStore((s) => s.setActiveWorkspace);

  const initialSignals = signalResponse?.signals || [];
  const { signals, meta, wsStatus } = useSignalsTelemetry(initialSignals);

  const latestWaitTime =
    Array.isArray(dataset?.rows) && dataset.rows.length > 0 && dataset.rows[0]?.[8] !== undefined
      ? dataset.rows[0][8]
      : null;

  const agents = agentResponse?.agents || [];

  const congestion = overview?.current_congestion || 'Optimal';
  const congestionVariant =
    congestion === 'Congested' || congestion === 'High'
      ? 'danger'
      : congestion === 'Moderate'
      ? 'warning'
      : 'success';

  const currentPhase = overview?.current_signal_phase || '—';
  const isAllRed = signals.length > 0 && signals.every((s) => (s.state || '').toUpperCase() === 'RED');
  const isYellow = signals.some((s) => (s.state || '').toUpperCase() === 'YELLOW') || currentPhase.includes('YELLOW');
  const isEmergency = overview?.ai_control_mode === 'EMERGENCY_GREEN_CORRIDOR';

  const phaseBadgeVariant = isEmergency
    ? 'danger'
    : isAllRed
    ? 'danger'
    : isYellow
    ? 'warning'
    : 'success';

  const mqttStatus = hardware?.mqtt_broker_status || systemHealth?.subsystems?.mqtt_broker || 'UNKNOWN';
  const esp32Status = hardware?.esp32_status || systemHealth?.subsystems?.esp32_nodes || 'UNKNOWN';

  return (
    <div className="space-y-6">
      {/* 1. Primary 4 KPI Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        <KpiCard
          label="Total Vehicles"
          value={overview?.total_vehicle_count ?? '—'}
          unit="veh"
          icon={Car}
          subtitle={
            overview?.avg_speed_kmh !== undefined
              ? `Average speed ${overview.avg_speed_kmh} km/h`
              : 'Waiting for SUMO telemetry'
          }
          badge={overview ? 'LIVE' : 'SYNCING'}
          badgeVariant={overview ? 'info' : 'neutral'}
        />

        <KpiCard
          label="Traffic Density"
          value={overview?.avg_density_veh_km ?? '—'}
          unit="veh/km"
          icon={Activity}
          subtitle={`Junction status: ${congestion}`}
          badge={congestion}
          badgeVariant={congestionVariant}
        />

        <KpiCard
          label="Avg Waiting Time"
          value={latestWaitTime !== null ? latestWaitTime : '—'}
          unit="sec"
          icon={Clock}
          subtitle="Latest TraCI junction interval"
        />

        <KpiCard
          label="Queue Length"
          value={overview?.total_queue_length_m ?? '—'}
          unit="m"
          icon={Layers}
          subtitle={`Level of Service: ${overview?.level_of_service ? `LOS ${overview.level_of_service}` : '—'}`}
          badge={overview?.level_of_service ? `LOS ${overview.level_of_service}` : undefined}
          badgeVariant={congestionVariant}
        />
      </div>

      {/* 2. Junction & Signal Phase Summary + System Health */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <SectionCard
          title="Junction & Active Signal Phase"
          subtitle={`Control mode: ${overview?.ai_control_mode || '—'} • Sequencing: ${
            overview?.signal_mode === 'one_by_one' ? '4-Phase Isolated' : '2-Phase Paired'
          }`}
          icon={TrafficCone}
          className="lg:col-span-7"
          action={
            <StatusBadge variant={phaseBadgeVariant} dot>
              {isAllRed ? 'ALL-RED CLEARANCE' : currentPhase}
            </StatusBadge>
          }
        >
          <div className="space-y-4">
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
              {['North', 'South', 'East', 'West'].map((dir) => {
                const sig = signals.find((s) => s.direction?.toLowerCase() === dir.toLowerCase());
                const state = (sig?.state || '—').toUpperCase();
                const rem = sig?.remaining_time ?? sig?.timer_remaining;
                const stateVariant =
                  state === 'GREEN'
                    ? 'success'
                    : state === 'YELLOW'
                    ? 'warning'
                    : state === 'RED'
                    ? 'danger'
                    : 'neutral';

                return (
                  <div
                    key={dir}
                    className="bg-[#11161D] border border-[#273242] rounded-lg p-3.5 flex flex-col justify-between gap-2.5"
                  >
                    <div className="flex items-center justify-between gap-1">
                      <span className="text-sm font-medium text-[#9CA3AF]">{dir}</span>
                      <StatusBadge variant={stateVariant}>{state}</StatusBadge>
                    </div>
                    <div className="flex items-baseline justify-between">
                      <span className="text-xl font-mono font-semibold text-[#F3F4F6]">
                        {rem !== undefined ? `${rem}s` : '—'}
                      </span>
                      <span className="text-xs font-mono text-[#6B7280]">
                        {sig?.signal_id || '—'}
                      </span>
                    </div>
                  </div>
                );
              })}
            </div>

            <div className="flex flex-wrap items-center justify-between gap-2 pt-3 border-t border-[#273242] text-sm text-[#9CA3AF]">
              <span>
                Active Scenario:{' '}
                <strong className="text-[#F3F4F6] font-medium">
                  {(overview?.active_scenario || 'normal').replace('_', ' ')}
                </strong>
              </span>
              <span className="font-mono text-xs text-[#6B7280]">
                WS /ws/signals: {wsStatus} {meta.decisionId ? `• ${meta.decisionId}` : ''}
              </span>
            </div>
          </div>
        </SectionCard>

        <SectionCard
          title="System & Hardware Health"
          subtitle="Backend, simulation engine, MQTT broker, and ESP32 node link"
          icon={Server}
          className="lg:col-span-5"
          action={
            <button
              type="button"
              onClick={() => setActiveWorkspace('hardware')}
              className="text-sm text-[#60A5FA] hover:text-[#93C5FD] flex items-center gap-1 transition-colors"
            >
              <span>Inspect</span>
              <ArrowRight className="w-4 h-4" />
            </button>
          }
        >
          <div className="space-y-3 text-sm">
            <div className="flex items-center justify-between p-3 rounded-lg bg-[#11161D] border border-[#273242]">
              <span className="text-[#9CA3AF]">FastAPI Backend</span>
              <StatusBadge variant={fastApiStatus === 'ONLINE' ? 'success' : 'warning'} dot>
                {fastApiStatus}
              </StatusBadge>
            </div>

            <div className="flex items-center justify-between p-3 rounded-lg bg-[#11161D] border border-[#273242]">
              <span className="text-[#9CA3AF]">SUMO Simulation Engine</span>
              <StatusBadge variant={sumoStatus === 'ONLINE' ? 'success' : 'neutral'} dot>
                {sumoStatus}
              </StatusBadge>
            </div>

            <div className="flex items-center justify-between p-3 rounded-lg bg-[#11161D] border border-[#273242]">
              <span className="text-[#9CA3AF]">MQTT Broker</span>
              <StatusBadge
                variant={mqttStatus === 'CONNECTED' || mqttStatus === 'HEALTHY' ? 'success' : 'warning'}
                dot
              >
                {mqttStatus}
              </StatusBadge>
            </div>

            <div className="flex items-center justify-between p-3 rounded-lg bg-[#11161D] border border-[#273242]">
              <div className="flex items-center gap-2">
                <Radio className="w-4 h-4 text-[#60A5FA]" />
                <span className="text-[#9CA3AF]">ESP32 Hardware Node</span>
              </div>
              <div className="flex items-center gap-2">
                {hardware?.wifi_rssi && (
                  <span className="text-xs font-mono text-[#6B7280] hidden sm:inline">
                    {hardware.wifi_rssi}
                  </span>
                )}
                <StatusBadge variant={esp32Status === 'ONLINE' ? 'success' : 'danger'} dot>
                  {esp32Status}
                </StatusBadge>
              </div>
            </div>
          </div>
        </SectionCard>
      </div>

      {/* 3. Concise 5-Agent Pipeline Status */}
      <SectionCard
        title="Agent Pipeline Status"
        subtitle={
          agentResponse?.pipeline_stage
            ? `Active pipeline stage: ${agentResponse.pipeline_stage}`
            : 'Real-time multi-agent orchestration status'
        }
        icon={Cpu}
        action={
          <button
            type="button"
            onClick={() => setActiveWorkspace('agents')}
            className="text-sm text-[#60A5FA] hover:text-[#93C5FD] flex items-center gap-1 transition-colors"
          >
            <span>Open Agent Inspector</span>
            <ArrowRight className="w-4 h-4" />
          </button>
        }
      >
        {agents.length === 0 ? (
          <div className="text-sm text-[#9CA3AF] py-4 text-center">
            Waiting for agent pipeline status from `/api/v1/agents`...
          </div>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3.5">
            {agents.map((agent) => (
              <div
                key={agent.id}
                onClick={() => setActiveWorkspace('agents')}
                className="bg-[#11161D] border border-[#273242] hover:border-[#35445A] rounded-lg p-3.5 space-y-2.5 cursor-pointer transition-colors"
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="text-sm font-semibold text-[#F3F4F6] truncate">
                    {agent.name}
                  </span>
                  <StatusBadge variant={agent.status === 'ACTIVE' ? 'success' : agent.status === 'HOLD' ? 'danger' : 'warning'}>
                    {agent.status}
                  </StatusBadge>
                </div>
                <p className="text-xs text-[#9CA3AF] line-clamp-2 min-h-[2.25rem]">
                  {agent.task}
                </p>
                <div className="flex items-center justify-between pt-2 border-t border-[#273242] text-xs font-mono text-[#6B7280]">
                  <span>{agent.stage}</span>
                  <span className="text-[#60A5FA]">{agent.latency_ms ?? '—'} ms</span>
                </div>
              </div>
            ))}
          </div>
        )}
      </SectionCard>
    </div>
  );
}
