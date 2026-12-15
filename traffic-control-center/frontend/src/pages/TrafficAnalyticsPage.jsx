import React from 'react';
import {
  ResponsiveContainer,
  AreaChart,
  Area,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
} from 'recharts';
import {
  Car,
  Gauge,
  Layers,
  Activity,
  BarChart3,
  Clock,
  ShieldCheck,
} from 'lucide-react';
import { useTrafficOverview } from '../api/queries/useTrafficOverview';
import { useTrends } from '../api/queries/useTrends';
import { useApproachData } from '../api/queries/useApproachData';
import { useDatasetPreview } from '../api/queries/useDatasetPreview';
import { useConnectionStore } from '../store/connectionStore';
import { KpiCard } from '../components/layout/KpiCard';
import { SectionCard } from '../components/layout/SectionCard';
import { AIPredictionPanel } from '../components/prediction/AIPredictionPanel';
import { soundEffects } from '../theme/soundEffects';

const TOOLTIP_STYLE = {
  backgroundColor: '#171E28',
  borderColor: '#273242',
  borderRadius: '8px',
  color: '#F3F4F6',
  fontSize: '12px',
};

function MetricAreaChart({ title, subtitle, data, dataKey, stroke, unit }) {
  return (
    <SectionCard title={title} subtitle={subtitle}>
      <div className="h-[220px] w-full">
        {!data || data.length === 0 ? (
          <div className="h-full flex items-center justify-center text-xs text-[#9CA3AF]">
            Collecting real-time samples...
          </div>
        ) : (
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={data}>
              <CartesianGrid strokeDasharray="3 3" stroke="#273242" vertical={false} />
              <XAxis dataKey="time" stroke="#6B7280" fontSize={11} tickLine={false} />
              <YAxis stroke="#6B7280" fontSize={11} tickLine={false} axisLine={false} />
              <Tooltip
                contentStyle={TOOLTIP_STYLE}
                formatter={(val) => [`${val} ${unit}`, title]}
              />
              <Area
                type="monotone"
                dataKey={dataKey}
                stroke={stroke}
                fill={stroke}
                fillOpacity={0.12}
                strokeWidth={2}
              />
            </AreaChart>
          </ResponsiveContainer>
        )}
      </div>
    </SectionCard>
  );
}

export function TrafficAnalyticsPage() {
  const { data: overview } = useTrafficOverview();
  const { data: trends } = useTrends();
  const { data: approachResponse } = useApproachData();
  const { data: dataset } = useDatasetPreview();
  const { trendTimeRange, setTrendTimeRange } = useConnectionStore();

  const latestWaitTime =
    Array.isArray(dataset?.rows) && dataset.rows.length > 0 && dataset.rows[0]?.[8] !== undefined
      ? dataset.rows[0][8]
      : null;

  const approaches = (approachResponse?.approaches || []).map((a) => ({
    name: a.approach?.split(' ')[0] || a.approach,
    vehicles: a.vehicle_count ?? 0,
    speed: a.avg_speed ?? 0,
    queue: a.queue_len ?? 0,
    density: a.density ?? 0,
  }));

  return (
    <div className="space-y-6">
      {/* 1. Available Backend Traffic Metrics Strip */}
      <div className="grid grid-cols-2 sm:grid-cols-3 xl:grid-cols-6 gap-4">
        <KpiCard
          label="Vehicle Count"
          value={overview?.total_vehicle_count ?? '—'}
          unit="veh"
          icon={Car}
        />
        <KpiCard
          label="Traffic Density"
          value={overview?.avg_density_veh_km ?? '—'}
          unit="veh/km"
          icon={Activity}
        />
        <KpiCard
          label="Avg Speed"
          value={overview?.avg_speed_kmh ?? '—'}
          unit="km/h"
          icon={Gauge}
        />
        <KpiCard
          label="Avg Waiting Time"
          value={latestWaitTime !== null ? latestWaitTime : '—'}
          unit="s"
          icon={Clock}
        />
        <KpiCard
          label="Queue Length"
          value={overview?.total_queue_length_m ?? '—'}
          unit="m"
          icon={Layers}
        />
        <KpiCard
          label="Throughput"
          value={overview?.throughput_vph ?? '—'}
          unit="vph"
          icon={BarChart3}
          subtitle={overview?.level_of_service ? `LOS ${overview.level_of_service}` : undefined}
        />
      </div>

      {/* Time Range Bar */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-[#171E28] border border-[#273242] rounded-xl px-4 py-3">
        <div className="flex items-center gap-2 text-sm text-[#9CA3AF]">
          <ShieldCheck className="w-4 h-4 text-[#60A5FA]" />
          <span>
            Displaying real backend time-series telemetry from <code className="font-mono text-[#F3F4F6]">/api/v1/trends</code>
          </span>
        </div>
        <div className="flex items-center bg-[#11161D] p-1 rounded-lg border border-[#273242] gap-1 text-sm font-mono">
          {['15m', '1h', '24h'].map((range) => (
            <button
              key={range}
              type="button"
              onClick={() => {
                soundEffects.playClick();
                setTrendTimeRange(range);
              }}
              className={`px-3 py-1 rounded-md transition-colors ${
                trendTimeRange === range
                  ? 'bg-[#3B82F6]/15 text-[#60A5FA] border border-[#3B82F6]/30'
                  : 'text-[#9CA3AF] hover:text-[#F3F4F6]'
              }`}
            >
              {range}
            </button>
          ))}
        </div>
      </div>

      {/* 2. Four Real Time-Series Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <MetricAreaChart
          title="Vehicle Volume Over Time"
          subtitle={`Window: ${trendTimeRange}`}
          data={trends?.volume_over_time}
          dataKey="volume"
          stroke="#3B82F6"
          unit="veh"
        />
        <MetricAreaChart
          title="Average Speed Over Time"
          subtitle={`Window: ${trendTimeRange}`}
          data={trends?.speed_over_time}
          dataKey="speed"
          stroke="#22C55E"
          unit="km/h"
        />
        <MetricAreaChart
          title="Queue Length Over Time"
          subtitle={`Window: ${trendTimeRange}`}
          data={trends?.queue_over_time}
          dataKey="queue"
          stroke="#F59E0B"
          unit="m"
        />
        <MetricAreaChart
          title="Traffic Density Over Time"
          subtitle={`Window: ${trendTimeRange}`}
          data={trends?.density_over_time}
          dataKey="density"
          stroke="#38BDF8"
          unit="veh/km"
        />
      </div>

      {/* 3. Approach Comparison Chart */}
      <SectionCard
        title="Approach Distribution (N / S / E / W)"
        subtitle="Live vehicle count, queue length (m), and density (veh/km) per approach"
        icon={BarChart3}
      >
        <div className="h-[240px] w-full">
          {approaches.length === 0 ? (
            <div className="h-full flex items-center justify-center text-xs text-[#9CA3AF]">
              Waiting for approach telemetry...
            </div>
          ) : (
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={approaches}>
                <CartesianGrid strokeDasharray="3 3" stroke="#273242" vertical={false} />
                <XAxis dataKey="name" stroke="#6B7280" fontSize={12} tickLine={false} />
                <YAxis stroke="#6B7280" fontSize={11} tickLine={false} axisLine={false} />
                <Tooltip contentStyle={TOOLTIP_STYLE} />
                <Bar dataKey="vehicles" name="Vehicles" fill="#3B82F6" radius={[4, 4, 0, 0]} />
                <Bar dataKey="queue" name="Queue (m)" fill="#F59E0B" radius={[4, 4, 0, 0]} />
                <Bar dataKey="density" name="Density (v/km)" fill="#22C55E" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          )}
        </div>
      </SectionCard>

      {/* 4. AI Predictive Forecasting */}
      <AIPredictionPanel />
    </div>
  );
}
