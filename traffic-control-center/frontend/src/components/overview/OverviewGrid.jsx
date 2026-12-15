import React from 'react';
import { OverviewCard } from './OverviewCard';
import { SustainabilityCard } from './SustainabilityCard';
import { useTrafficOverview } from '../../api/queries/useTrafficOverview';
import { Car, Gauge, Layers, ShieldCheck, Activity, BarChart3, Radio, Bot } from 'lucide-react';

export function OverviewGrid() {
  const { data: overview } = useTrafficOverview();

  const metrics = [
    {
      label: 'Vehicle Volume',
      value: overview?.total_vehicle_count ?? 148,
      unit: 'veh',
      icon: Car,
      badge: 'LIVE',
      badgeType: 'cyan',
    },
    {
      label: 'Avg Speed',
      value: overview?.avg_speed_kmh ?? 34.2,
      unit: 'km/h',
      icon: Gauge,
      badge: 'SENSOR',
      badgeType: 'default',
    },
    {
      label: 'Queue Length',
      value: overview?.total_queue_length_m ?? 14.5,
      unit: 'm',
      icon: Layers,
    },
    {
      label: 'Traffic Density',
      value: overview?.avg_density_veh_km ?? 26.8,
      unit: 'veh/km',
      icon: Activity,
    },
    {
      label: 'Throughput',
      value: overview?.throughput_vph ?? 1890,
      unit: 'v/h',
      icon: BarChart3,
    },
    {
      label: 'Level of Service',
      value: overview?.level_of_service ? `LOS ${overview.level_of_service}` : 'LOS A',
      unit: '',
      icon: ShieldCheck,
      valueColor: 'text-[#22C55E]',
      badge: 'OPTIMAL',
      badgeType: 'green',
    },
    {
      label: 'Active Signals',
      value: overview?.active_signals ?? 4,
      unit: 'heads',
      icon: Radio,
      badge: 'SYNC',
      badgeType: 'cyan',
    },
    {
      label: 'AI Control Mode',
      value: 'SUPERVISORY ADAPTIVE',
      unit: '',
      icon: Bot,
      valueColor: 'text-[#E5E7EB]',
      badge: 'AI ACTIVE',
      badgeType: 'cyan',
    },
  ];

  return (
    <div className="space-y-4 select-none">
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-3.5">
        {metrics.map((m, idx) => (
          <OverviewCard key={idx} {...m} />
        ))}
      </div>
      <SustainabilityCard />
    </div>
  );
}
