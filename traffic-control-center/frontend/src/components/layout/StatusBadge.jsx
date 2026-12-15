import React from 'react';

const VARIANTS = {
  success: 'bg-[#22C55E]/10 text-[#22C55E] border-[#22C55E]/25',
  warning: 'bg-[#F59E0B]/10 text-[#F59E0B] border-[#F59E0B]/25',
  danger: 'bg-[#EF4444]/10 text-[#EF4444] border-[#EF4444]/25',
  info: 'bg-[#3B82F6]/10 text-[#60A5FA] border-[#3B82F6]/25',
  neutral: 'bg-[#1E2734] text-[#9CA3AF] border-[#273242]',
};

const DOTS = {
  success: 'bg-[#22C55E]',
  warning: 'bg-[#F59E0B]',
  danger: 'bg-[#EF4444]',
  info: 'bg-[#3B82F6]',
  neutral: 'bg-[#6B7280]',
};

export function StatusBadge({
  children,
  variant = 'neutral',
  dot = false,
  className = '',
}) {
  return (
    <span
      className={`inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-md border text-xs font-mono font-medium whitespace-nowrap ${
        VARIANTS[variant] || VARIANTS.neutral
      } ${className}`}
    >
      {dot && (
        <span className={`w-1.5 h-1.5 rounded-full shrink-0 ${DOTS[variant] || DOTS.neutral}`} />
      )}
      <span>{children}</span>
    </span>
  );
}
