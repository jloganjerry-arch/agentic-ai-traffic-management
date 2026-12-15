import React, { useState } from 'react';
import { TrendingUp, Clock, AlertTriangle, ShieldCheck, Gauge } from 'lucide-react';
import { useAIPredictions } from '../../api/queries/useAIPredictions';
import { SectionCard } from '../layout/SectionCard';
import { StatusBadge } from '../layout/StatusBadge';
import { soundEffects } from '../../theme/soundEffects';

export function AIPredictionPanel() {
  const { data: predictionsData } = useAIPredictions();
  const [selectedHorizon, setSelectedHorizon] = useState(15);

  const horizons = predictionsData?.horizons ?? {};
  const currentPrediction = horizons[`horizon_${selectedHorizon}m`];

  const getStatusInfo = (level) => {
    switch (level) {
      case 'Congested':
        return { variant: 'danger', icon: AlertTriangle, label: 'Bottleneck Warning' };
      case 'Moderate':
        return { variant: 'warning', icon: Gauge, label: 'Moderate Queue Surge' };
      default:
        return { variant: 'success', icon: ShieldCheck, label: 'Optimal Flow Projected' };
    }
  };

  const statusInfo = getStatusInfo(currentPrediction?.projected_congestion_level);
  const StatusIcon = statusInfo.icon;

  return (
    <SectionCard
      title="Predictive Congestion Forecast"
      subtitle="Short-horizon traffic projections from /api/v1/predictions"
      icon={TrendingUp}
      action={
        <div className="flex items-center bg-[#11161D] p-1 rounded-lg border border-[#273242] gap-1">
          {[15, 30, 60].map((mins) => {
            const active = selectedHorizon === mins;
            return (
              <button
                key={mins}
                type="button"
                onClick={() => {
                  soundEffects.playClick();
                  setSelectedHorizon(mins);
                }}
                className={`flex items-center gap-1.5 px-3 py-1 rounded-md text-sm font-mono transition-colors ${
                  active
                    ? 'bg-[#3B82F6]/15 text-[#60A5FA] border border-[#3B82F6]/30'
                    : 'text-[#9CA3AF] hover:text-[#F3F4F6]'
                }`}
              >
                <Clock className="w-3.5 h-3.5" />
                <span>+{mins}m</span>
              </button>
            );
          })}
        </div>
      }
    >
      {!currentPrediction ? (
        <div className="text-sm text-[#9CA3AF] py-6 text-center">
          Waiting for prediction telemetry from `/api/v1/predictions`...
        </div>
      ) : (
        <div className="space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-3 pb-3 border-b border-[#273242]">
            <div className="flex items-center gap-3">
              <StatusBadge variant={statusInfo.variant} dot>
                <StatusIcon className="w-3.5 h-3.5 mr-1" />
                {statusInfo.label}
              </StatusBadge>
              <span className="text-sm font-mono text-[#9CA3AF]">
                Target Time: <strong className="text-[#F3F4F6]">{currentPrediction.target_time}</strong>
              </span>
            </div>

            <div className="flex items-center gap-2 text-sm font-mono">
              <span className="text-[#9CA3AF]">Bottleneck Risk:</span>
              <span className="font-semibold text-[#F3F4F6]">
                {currentPrediction.bottleneck_risk_score}%
              </span>
              <span className="text-[#6B7280]">
                (Confidence {Math.round((currentPrediction.confidence || 0) * 100)}%)
              </span>
            </div>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3.5">
            <div className="bg-[#11161D] border border-[#273242] rounded-lg p-3.5">
              <span className="text-xs text-[#9CA3AF] block">Projected Vehicles</span>
              <span className="text-xl font-mono font-semibold text-[#F3F4F6]">
                {currentPrediction.projected_vehicle_count}
              </span>
            </div>
            <div className="bg-[#11161D] border border-[#273242] rounded-lg p-3.5">
              <span className="text-xs text-[#9CA3AF] block">Projected Speed</span>
              <span className="text-xl font-mono font-semibold text-[#60A5FA]">
                {currentPrediction.projected_avg_speed_kmh} km/h
              </span>
            </div>
            <div className="bg-[#11161D] border border-[#273242] rounded-lg p-3.5">
              <span className="text-xs text-[#9CA3AF] block">Queue Forecast</span>
              <span className="text-xl font-mono font-semibold text-[#F59E0B]">
                {currentPrediction.projected_queue_length_m} m
              </span>
            </div>
            <div className="bg-[#11161D] border border-[#273242] rounded-lg p-3.5">
              <span className="text-xs text-[#9CA3AF] block">Projected LOS</span>
              <span className="text-xl font-mono font-semibold text-[#22C55E]">
                LOS {currentPrediction.projected_level_of_service}
              </span>
            </div>
          </div>

          <div className="bg-[#11161D] border border-[#273242] rounded-lg p-3.5 flex flex-wrap items-center justify-between gap-2 text-sm">
            <div>
              <span className="text-[#9CA3AF] mr-2">AI Recommendation:</span>
              <span className="text-[#F3F4F6]">{currentPrediction.ai_recommendation}</span>
            </div>
            <StatusBadge variant="info">{currentPrediction.action_code}</StatusBadge>
          </div>
        </div>
      )}
    </SectionCard>
  );
}
