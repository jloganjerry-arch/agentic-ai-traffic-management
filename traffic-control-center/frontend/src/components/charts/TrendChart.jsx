import React from 'react';
import { SectionCard } from '../layout/SectionCard';
import { useTrends } from '../../api/queries/useTrends';
import { useConnectionStore } from '../../store/connectionStore';
import { ResponsiveContainer, AreaChart, Area, XAxis, YAxis, Tooltip, CartesianGrid } from 'recharts';
import { BarChart2 } from 'lucide-react';
import { soundEffects } from '../../theme/soundEffects';

export function TrendChart() {
  const { data: trends } = useTrends();
  const { trendTimeRange, setTrendTimeRange } = useConnectionStore();

  const volumeData = trends?.volume_over_time ?? [];

  return (
    <SectionCard
      title="Traffic Volume Time-Series Analytics"
      icon={BarChart2}
      action={
        <div className="flex items-center space-x-2">
          <span className="text-[10px] font-mono text-[#94A3B8] bg-[#0F1720] px-2 py-0.5 rounded border border-[#263548]">
            Source: {trends?.source || 'SUMO TraCI'}
          </span>
          <div className="flex items-center bg-[#0F1720] p-0.5 rounded-lg border border-[#263548] text-xs">
            {['15m', '1h', '24h'].map((range) => (
              <button
                key={range}
                onClick={() => {
                  soundEffects.playClick();
                  setTrendTimeRange(range);
                }}
                className={`px-2.5 py-0.5 rounded font-mono text-[11px] transition-colors ${
                  trendTimeRange === range
                    ? 'bg-[#192536] text-[#22B8CF] font-medium border border-[#22B8CF]/30'
                    : 'text-[#94A3B8] hover:text-[#E5E7EB]'
                }`}
              >
                {range}
              </button>
            ))}
          </div>
        </div>
      }
    >
      <div className="h-[220px] w-full">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={volumeData}>
            <defs>
              <linearGradient id="itsCyanGradient" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#22B8CF" stopOpacity={0.2} />
                <stop offset="95%" stopColor="#22B8CF" stopOpacity={0.0} />
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="2 2" stroke="#263548" vertical={false} />
            <XAxis dataKey="time" stroke="#64748B" fontSize={11} tickLine={false} />
            <YAxis stroke="#64748B" fontSize={11} tickLine={false} axisLine={false} />
            <Tooltip
              contentStyle={{
                backgroundColor: '#151F2D',
                borderColor: '#263548',
                borderRadius: '8px',
                color: '#E5E7EB',
                fontSize: '12px',
              }}
              itemStyle={{ color: '#22B8CF' }}
            />
            <Area
              type="monotone"
              dataKey="volume"
              stroke="#22B8CF"
              fill="url(#itsCyanGradient)"
              strokeWidth={1.5}
            />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </SectionCard>
  );
}
