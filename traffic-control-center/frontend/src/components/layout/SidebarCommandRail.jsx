import React from 'react';
import {
  LayoutDashboard,
  Sliders,
  BarChart2,
  Cpu,
  Terminal,
  Siren,
  ChevronLeft,
  ChevronRight,
  ShieldCheck,
  Zap,
  Radio,
  Server,
  X
} from 'lucide-react';
import { useUIStore } from '../../store/uiStore';
import { useScenarioStore } from '../../store/scenarioStore';
import { useConnectionStore } from '../../store/connectionStore';
import { useEmergencyControl } from '../../api/queries/useEmergencyControl';
import { soundEffects } from '../../theme/soundEffects';

export function SidebarCommandRail() {
  const {
    activeWorkspace,
    setActiveWorkspace,
    isSidebarCollapsed,
    toggleSidebar,
    isMobileDrawerOpen,
    setMobileDrawerOpen
  } = useUIStore();

  const { emergencyActive, emergencyRoute, emergencyVehicleType, setEmergencyDispatch } = useScenarioStore();
  const { sumoStatus, mqttStatus, fastApiStatus } = useConnectionStore();
  const { triggerEmergencyCorridor } = useEmergencyControl();

  const navigationItems = [
    {
      id: 'overview',
      label: 'Home (Overview)',
      shortLabel: 'Home',
      description: 'Central operations summary, traffic condition & signals',
      icon: LayoutDashboard,
      badge: 'LIVE',
    },
    {
      id: 'tactical',
      label: 'Simulation & Signals',
      shortLabel: 'Signals',
      description: '2D network intersection, signal heads & timing mode',
      icon: Sliders,
      badge: 'RUNNING',
    },
    {
      id: 'analytics',
      label: 'Trends & Forecasts',
      shortLabel: 'Analytics',
      description: 'Time-series volume, approach density & delay predictions',
      icon: BarChart2,
      badge: 'DATA',
    },
    {
      id: 'agents',
      label: 'AI Engine (Technical)',
      shortLabel: 'AI Engine',
      description: '5-Agent collaborative pipeline, supervisory logic & audit',
      icon: Cpu,
      badge: 'AUTONOMOUS',
    },
    {
      id: 'hardware',
      label: 'Hardware & Logs',
      shortLabel: 'Hardware',
      description: 'ESP32 edge controllers, MQTT bridge & raw system logs',
      icon: Terminal,
      badge: 'EDGE',
    },
  ];

  const handleQuickEmergencyTrigger = (direction) => {
    const nextActive = !emergencyActive;
    if (nextActive) {
      soundEffects.playEmergencySiren();
    } else {
      soundEffects.playClick();
    }
    setEmergencyDispatch('ambulance', direction, nextActive);
    triggerEmergencyCorridor.mutate({
      active: nextActive,
      direction: direction,
      vehicle_type: 'ambulance',
    });
  };

  return (
    <>
      {/* Mobile Drawer Backdrop */}
      {isMobileDrawerOpen && (
        <div
          className="fixed inset-0 bg-black/75 z-40 md:hidden backdrop-blur-sm transition-opacity"
          onClick={() => setMobileDrawerOpen(false)}
        />
      )}

      <aside
        className={`fixed inset-y-0 left-0 z-50 md:relative md:z-30 flex flex-col shrink-0 h-full max-h-screen md:max-h-[calc(100vh-4rem)] border-r border-[#263548] bg-[#0F1720] transition-all duration-300 select-none overflow-hidden ${
          isMobileDrawerOpen ? 'translate-x-0 w-[270px] shadow-2xl' : '-translate-x-full md:translate-x-0'
        } ${
          isSidebarCollapsed ? 'md:w-[72px]' : 'md:w-[260px]'
        }`}
      >
        {/* Rail Top Header: Section Label & Collapse Button / Close Button */}
        <div className="flex h-12 shrink-0 items-center justify-between border-b border-[#263548] px-3">
          <div className="flex items-center space-x-2">
            <span className="text-[11px] font-semibold uppercase tracking-wider text-[#94A3B8]">
              Control Console
            </span>
          </div>

          {/* Mobile Close Button */}
          <button
            type="button"
            onClick={() => setMobileDrawerOpen(false)}
            className="md:hidden p-1.5 rounded-lg border border-[#263548] bg-[#151F2D] hover:bg-[#192536] text-[#94A3B8] hover:text-[#E5E7EB] transition-colors"
            title="Close Console"
          >
            <X className="h-4 w-4" />
          </button>

          {/* Desktop Collapse Button */}
          <button
            type="button"
            onClick={() => {
              soundEffects.playClick();
              toggleSidebar();
            }}
            className={`hidden md:flex p-1.5 rounded-lg border border-[#263548] bg-[#151F2D] hover:bg-[#192536] text-[#94A3B8] hover:text-[#E5E7EB] transition-colors ${
              isSidebarCollapsed ? 'mx-auto' : ''
            }`}
            title={isSidebarCollapsed ? 'Expand Console Rail' : 'Collapse Console Rail'}
          >
            {isSidebarCollapsed ? <ChevronRight className="h-3.5 w-3.5" /> : <ChevronLeft className="h-3.5 w-3.5" />}
          </button>
        </div>

      {/* Main Console Body */}
      <div className="flex-1 overflow-y-auto overflow-x-hidden space-y-4 py-3">
        {/* EMERGENCY PRIORITY HUB (Real Operations Console Look) */}
        <div className="px-2.5">
          {!isSidebarCollapsed ? (
            <div
              className={`rounded-xl p-3 border transition-colors ${
                emergencyActive
                  ? 'bg-[#241216] border-[#EF4444]'
                  : 'bg-[#181216] border-[#991B1B]/60'
              }`}
            >
              {/* Header */}
              <div className="flex items-center justify-between mb-2 pb-2 border-b border-[#7F1D1D]/50">
                <div className="flex items-center space-x-2">
                  <Siren className={`h-4 w-4 ${emergencyActive ? 'text-[#EF4444] animate-pulse' : 'text-[#EF4444]'}`} />
                  <span className="text-xs font-bold uppercase tracking-wider text-[#E5E7EB]">
                    Emergency Preemption
                  </span>
                </div>
                <span
                  className={`text-[9px] font-mono font-bold px-2 py-0.5 rounded border ${
                    emergencyActive
                      ? 'bg-[#EF4444] text-white border-[#EF4444]'
                      : 'bg-[#151F2D] text-[#EF4444] border-[#991B1B]'
                  }`}
                >
                  {emergencyActive ? 'ACTIVE' : 'READY'}
                </span>
              </div>

              {/* Controls */}
              {emergencyActive ? (
                <div className="space-y-2">
                  <div className="bg-[#151F2D] border border-[#EF4444]/40 rounded-lg p-2 text-xs">
                    <div className="font-bold flex items-center space-x-1.5 text-[#EF4444]">
                      <Zap className="h-3.5 w-3.5" />
                      <span>CORRIDOR LOCKED: {emergencyRoute}</span>
                    </div>
                    <div className="text-[#94A3B8] text-[11px] mt-0.5">
                      Vehicle Priority: <span className="text-[#E5E7EB] font-bold uppercase">{emergencyVehicleType}</span>
                    </div>
                  </div>
                  <button
                    type="button"
                    onClick={() => handleQuickEmergencyTrigger(emergencyRoute)}
                    className="w-full py-2 px-3 bg-[#192536] hover:bg-[#263548] text-[#E5E7EB] rounded-lg text-xs font-semibold border border-[#263548] hover:border-[#22C55E] transition-colors flex items-center justify-center space-x-1.5 cursor-pointer"
                  >
                    <ShieldCheck className="h-4 w-4 text-[#22C55E]" />
                    <span>DISENGAGE PREEMPTION</span>
                  </button>
                </div>
              ) : (
                <div className="grid grid-cols-2 gap-2">
                  <button
                    type="button"
                    onClick={() => handleQuickEmergencyTrigger('North-South')}
                    className="py-2 px-2 bg-[#2A161A] hover:bg-[#381B20] text-[#E5E7EB] rounded-lg text-[11px] font-medium border border-[#991B1B]/70 hover:border-[#EF4444] transition-colors flex flex-col items-center justify-center space-y-0.5 cursor-pointer"
                  >
                    <span className="text-sm">🚑</span>
                    <span className="text-[10px] font-bold">N-S AMBULANCE</span>
                  </button>
                  <button
                    type="button"
                    onClick={() => handleQuickEmergencyTrigger('East-West')}
                    className="py-2 px-2 bg-[#2A161A] hover:bg-[#381B20] text-[#E5E7EB] rounded-lg text-[11px] font-medium border border-[#991B1B]/70 hover:border-[#EF4444] transition-colors flex flex-col items-center justify-center space-y-0.5 cursor-pointer"
                  >
                    <span className="text-sm">🚑</span>
                    <span className="text-[10px] font-bold">E-W AMBULANCE</span>
                  </button>
                </div>
              )}
            </div>
          ) : (
            /* Collapsed mini emergency trigger */
            <div className="flex flex-col items-center py-1">
              <button
                type="button"
                onClick={() => handleQuickEmergencyTrigger('North-South')}
                className={`flex h-10 w-10 items-center justify-center rounded-lg border transition-colors ${
                  emergencyActive
                    ? 'bg-[#EF4444] border-white text-white'
                    : 'bg-[#241216] border-[#991B1B] text-[#EF4444] hover:bg-[#381B20]'
                }`}
                title="1-Click Emergency Preemption (N-S Ambulance)"
              >
                <Siren className="h-5 w-5" />
              </button>
              <span className="text-[9px] font-bold text-[#EF4444] mt-1 uppercase font-mono">
                {emergencyActive ? 'ACTIVE' : 'SOS'}
              </span>
            </div>
          )}
        </div>

        {/* Operational Navigation List - Subtle & Professional */}
        <nav className="space-y-1 px-2.5">
          {!isSidebarCollapsed && (
            <div className="px-2 pb-1">
              <span className="text-[10px] font-semibold tracking-wider text-[#64748B] uppercase">
                Console Navigation
              </span>
            </div>
          )}

          {navigationItems.map((item) => {
            const Icon = item.icon;
            const isActive = activeWorkspace === item.id;

            return (
              <button
                key={item.id}
                type="button"
                onClick={() => {
                  soundEffects.playClick();
                  setActiveWorkspace(item.id);
                  setMobileDrawerOpen(false);
                }}
                className={`group relative flex w-full items-center rounded-lg p-2.5 text-left transition-colors cursor-pointer ${
                  isActive
                    ? 'bg-[#192536] text-[#22B8CF] border-l-2 border-[#22B8CF]'
                    : 'text-[#94A3B8] hover:bg-[#151F2D] hover:text-[#E5E7EB]'
                } ${isSidebarCollapsed ? 'justify-center' : ''}`}
                title={isSidebarCollapsed ? item.label : ''}
              >
                <Icon
                  className={`h-4 w-4 shrink-0 transition-colors ${
                    isActive ? 'text-[#22B8CF]' : 'text-[#64748B] group-hover:text-[#94A3B8]'
                  } ${!isSidebarCollapsed ? 'mr-3' : ''}`}
                />

                {!isSidebarCollapsed && (
                  <div className="min-w-0 flex-1">
                    <div className="flex items-center justify-between">
                      <span className={`text-xs font-medium truncate ${isActive ? 'text-[#E5E7EB] font-semibold' : ''}`}>
                        {item.label}
                      </span>
                      <span
                        className={`text-[9px] font-mono px-1.5 py-0.2 rounded border ${
                          isActive
                            ? 'bg-[#151F2D] text-[#22B8CF] border-[#22B8CF]/40'
                            : 'bg-[#151F2D] text-[#64748B] border-[#263548]'
                        }`}
                      >
                        {item.badge}
                      </span>
                    </div>
                  </div>
                )}
              </button>
            );
          })}
        </nav>
      </div>

      {/* Rail Bottom System Health */}
      {!isSidebarCollapsed && (
        <div className="border-t border-[#263548] p-3 bg-[#0F1720] text-xs space-y-1.5">
          <div className="flex items-center justify-between text-[#94A3B8]">
            <span className="flex items-center space-x-1.5">
              <span className="w-1.5 h-1.5 rounded-full bg-[#22C55E]" />
              <span className="text-[11px]">System Status</span>
            </span>
            <span className="text-[10px] font-mono text-[#22C55E] font-medium">ONLINE</span>
          </div>
          <div className="flex items-center justify-between text-[#64748B] text-[10px]">
            <span>Mode:</span>
            <span className="font-mono text-[#94A3B8]">Adaptive Split</span>
          </div>
        </div>
      )}
      </aside>
    </>
  );
}
