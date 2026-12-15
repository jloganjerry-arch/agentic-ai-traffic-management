import React from 'react';

export function SectionCard({
  title,
  subtitle,
  icon: Icon,
  action,
  children,
  className = '',
  noPadding = false,
}) {
  return (
    <section
      className={`bg-[#171E28] rounded-xl border border-[#273242] overflow-hidden ${className}`}
    >
      {(title || action) && (
        <div className="px-5 py-3.5 border-b border-[#273242] flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-2.5 min-w-0">
            {Icon && (
              <div className="p-1.5 rounded-lg bg-[#1E2734] border border-[#273242] text-[#60A5FA] shrink-0">
                <Icon className="w-4 h-4" />
              </div>
            )}
            <div className="min-w-0">
              <h2 className="text-base font-semibold text-[#F3F4F6] tracking-tight truncate">
                {title}
              </h2>
              {subtitle && (
                <p className="text-sm text-[#9CA3AF] truncate">{subtitle}</p>
              )}
            </div>
          </div>
          {action && <div className="shrink-0">{action}</div>}
        </div>
      )}
      <div className={noPadding ? '' : 'p-5'}>{children}</div>
    </section>
  );
}
