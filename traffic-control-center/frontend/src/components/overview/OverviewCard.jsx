import React from 'react';

export function OverviewCard({
  label,
  value,
  unit,
  icon: Icon,
  trend,
  badge,
  badgeType = 'default', // 'cyan' | 'green' | 'amber' | 'default'
  valueColor = 'text-[#E5E7EB]'
}) {
  const badgeColors = {
    cyan: 'bg-[#192536] text-[#22B8CF] border-[#22B8CF]/30',
    green: 'bg-[#192536] text-[#22C55E] border-[#22C55E]/30',
    amber: 'bg-[#192536] text-[#F59E0B] border-[#F59E0B]/30',
    default: 'bg-[#192536] text-[#94A3B8] border-[#263548]',
  };

  return (
    <div className="bg-[#151F2D] p-4 rounded-xl border border-[#263548] flex items-center justify-between transition-colors hover:border-[#33465E]">
      <div className="min-w-0 flex-1">
        <div className="flex items-center space-x-2 mb-1.5">
          <p className="text-[10px] font-semibold uppercase tracking-wider text-[#94A3B8]">
            {label}
          </p>
          {badge && (
            <span className={`text-[9px] font-mono px-1.5 py-0.2 rounded font-medium border ${badgeColors[badgeType] || badgeColors.default}`}>
              {badge}
            </span>
          )}
        </div>

        <div className="flex items-baseline space-x-1.5">
          <span className={`text-2xl lg:text-3xl font-bold tracking-tight ${valueColor}`}>
            {value}
          </span>
          {unit && (
            <span className="text-xs text-[#64748B] font-mono font-normal">
              {unit}
            </span>
          )}
        </div>

        {trend && (
          <p className="text-[11px] text-[#94A3B8] mt-1">
            {trend}
          </p>
        )}
      </div>

      {Icon && (
        <div className="p-2.5 rounded-lg bg-[#192536] border border-[#263548] text-[#22B8CF] shrink-0 ml-3">
          <Icon className="w-4 h-4" />
        </div>
      )}
    </div>
  );
}
