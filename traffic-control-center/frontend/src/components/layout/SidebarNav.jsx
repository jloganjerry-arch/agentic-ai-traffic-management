import React from 'react';
import {
  LayoutDashboard,
  MonitorPlay,
  Cpu,
  BarChart3,
  TrafficCone,
  Radio,
  Sliders,
  FileBarChart2,
  Settings,
  ChevronLeft,
  ChevronRight,
  X,
  Activity,
} from 'lucide-react';
import { useUIStore } from '../../store/uiStore';
import { useConnectionStore } from '../../store/connectionStore';
import { soundEffects } from '../../theme/soundEffects';

const NAV_ITEMS = [
  { id: 'overview', label: 'Overview', icon: LayoutDashboard },
  { id: 'simulation', label: 'Live Simulation', icon: MonitorPlay },
  { id: 'agents', label: 'Agent Intelligence', icon: Cpu },
  { id: 'analytics', label: 'Traffic Analytics', icon: BarChart3 },
  { id: 'signals', label: 'Signal Control', icon: TrafficCone },
  { id: 'hardware', label: 'Hardware & Comm', icon: Radio },
  { id: 'scenarios', label: 'Scenario Management', icon: Sliders },
  { id: 'experiments', label: 'Experiments & Reports', icon: FileBarChart2 },
  { id: 'settings', label: 'Settings', icon: Settings },
];

export function SidebarNav() {
  const {
    activeWorkspace,
    setActiveWorkspace,
    isSidebarCollapsed,
    toggleSidebar,
    isMobileDrawerOpen,
    setMobileDrawerOpen,
  } = useUIStore();

  const { fastApiStatus, sumoStatus, esp32Status } = useConnectionStore();
  const isApiOnline = fastApiStatus === 'ONLINE';

  const handleSelect = (id) => {
    soundEffects.playClick();
    setActiveWorkspace(id);
    setMobileDrawerOpen(false);
  };

  return (
    <>
      {isMobileDrawerOpen && (
        <div
          className="fixed inset-0 bg-black/60 z-40 lg:hidden backdrop-blur-sm"
          onClick={() => setMobileDrawerOpen(false)}
        />
      )}

      <aside
        className={`fixed inset-y-0 left-0 z-50 lg:relative lg:z-30 flex flex-col shrink-0 h-full border-r border-[#273242] bg-[#11161D] transition-all duration-200 select-none ${
          isMobileDrawerOpen
            ? 'translate-x-0 w-[256px]'
            : '-translate-x-full lg:translate-x-0'
        } ${isSidebarCollapsed ? 'lg:w-[74px]' : 'lg:w-[264px]'}`}
      >
        {/* Brand Header */}
        <div className="h-16 px-4 border-b border-[#273242] flex items-center justify-between shrink-0">
          <div className={`flex items-center gap-3 min-w-0 ${isSidebarCollapsed ? 'lg:justify-center lg:w-full' : ''}`}>
            <div className="w-9 h-9 rounded-lg bg-[#3B82F6]/15 border border-[#3B82F6]/30 text-[#60A5FA] flex items-center justify-center shrink-0">
              <Activity className="w-5 h-5" />
            </div>
            {!isSidebarCollapsed && (
              <div className="min-w-0">
                <div className="text-base font-semibold text-[#F3F4F6] tracking-tight truncate">
                  ITS Control Center
                </div>
                <div className="text-xs font-mono text-[#6B7280] truncate">
                  Multi-Agent Traffic AI
                </div>
              </div>
            )}
          </div>

          <button
            type="button"
            onClick={() => setMobileDrawerOpen(false)}
            className="lg:hidden p-1.5 rounded-lg text-[#9CA3AF] hover:text-[#F3F4F6] hover:bg-[#1E2734]"
            aria-label="Close navigation"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        {/* Navigation Items */}
        <nav className="flex-1 overflow-y-auto px-3 py-4 space-y-1.5">
          {!isSidebarCollapsed && (
            <div className="px-2.5 pb-1.5 text-xs font-semibold uppercase tracking-wider text-[#6B7280]">
              Control Modules
            </div>
          )}

          {NAV_ITEMS.map((item) => {
            const Icon = item.icon;
            const isActive = activeWorkspace === item.id;
            return (
              <button
                key={item.id}
                type="button"
                onClick={() => handleSelect(item.id)}
                title={isSidebarCollapsed ? item.label : undefined}
                className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-left text-sm font-medium transition-colors ${
                  isActive
                    ? 'bg-[#3B82F6]/12 text-[#F3F4F6] border border-[#3B82F6]/30'
                    : 'text-[#9CA3AF] hover:text-[#F3F4F6] hover:bg-[#171E28] border border-transparent'
                } ${isSidebarCollapsed ? 'lg:justify-center lg:px-0' : ''}`}
              >
                <Icon
                  className={`w-4 h-4 shrink-0 ${
                    isActive ? 'text-[#60A5FA]' : 'text-[#6B7280]'
                  }`}
                />
                {!isSidebarCollapsed && (
                  <span className="truncate">{item.label}</span>
                )}
              </button>
            );
          })}
        </nav>

        {/* Bottom Status & Collapse Toggle */}
        <div className="border-t border-[#273242] p-3 space-y-2.5 shrink-0">
          {!isSidebarCollapsed && (
            <div className="rounded-lg bg-[#171E28] border border-[#273242] p-3 space-y-1.5 text-xs">
              <div className="flex items-center justify-between">
                <span className="text-[#9CA3AF]">Backend API</span>
                <span className={`font-mono font-medium ${isApiOnline ? 'text-[#22C55E]' : 'text-[#F59E0B]'}`}>
                  {fastApiStatus}
                </span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-[#9CA3AF]">SUMO Engine</span>
                <span className={`font-mono font-medium ${sumoStatus === 'ONLINE' ? 'text-[#22C55E]' : 'text-[#9CA3AF]'}`}>
                  {sumoStatus}
                </span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-[#9CA3AF]">ESP32 Node</span>
                <span className={`font-mono font-medium ${esp32Status === 'ONLINE' ? 'text-[#22C55E]' : 'text-[#9CA3AF]'}`}>
                  {esp32Status}
                </span>
              </div>
            </div>
          )}

          <button
            type="button"
            onClick={() => {
              soundEffects.playClick();
              toggleSidebar();
            }}
            className="hidden lg:flex w-full items-center justify-center gap-2 py-2 px-2.5 rounded-lg bg-[#171E28] hover:bg-[#1E2734] border border-[#273242] text-sm text-[#9CA3AF] hover:text-[#F3F4F6] transition-colors"
            title={isSidebarCollapsed ? 'Expand sidebar' : 'Collapse sidebar'}
          >
            {isSidebarCollapsed ? (
              <ChevronRight className="w-4 h-4" />
            ) : (
              <>
                <ChevronLeft className="w-4 h-4" />
                <span>Collapse Sidebar</span>
              </>
            )}
          </button>
        </div>
      </aside>
    </>
  );
}
