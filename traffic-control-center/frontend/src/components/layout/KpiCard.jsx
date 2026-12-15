import React from 'react';
import { StatusBadge } from './StatusBadge';

export function KpiCard({
  label,
  value,
  unit = '',
  subtitle = '',
  icon: Icon,
  badge,
  badgeVariant = 'neutral',
  valueClassName = 'text-[#F3F4F6]',
}) {
  return (
    <div className="bg-[#171E28] border border-[#273242] rounded-xl p-4 sm:p-5 transition-colors hover:border-[#35445A] flex flex-col justify-between gap-3">
      <div className="flex items-center justify-between gap-2">
        <span className="text-xs font-medium uppercase tracking-wider text-[#9CA3AF]">
          {label}
        </span>
        {badge ? (
          <StatusBadge variant={badgeVariant}>{badge}</StatusBadge>
        ) : Icon ? (
          <div className="p-2 rounded-lg bg-[#1E2734] border border-[#273242] text-[#60A5FA]">
            <Icon className="w-4 h-4" />
          </div>
        ) : null}
      </div>

      <div className="flex items-baseline gap-2">
        <span className={`text-3xl font-semibold font-mono tracking-tight ${valueClassName}`}>
          {value ?? '—'}
        </span>
        {unit && (
          <span className="text-sm font-mono text-[#6B7280]">{unit}</span>
        )}
      </div>

      {subtitle && (
        <p className="text-sm text-[#9CA3AF] truncate">{subtitle}</p>
      )}
    </div>
  );
}
