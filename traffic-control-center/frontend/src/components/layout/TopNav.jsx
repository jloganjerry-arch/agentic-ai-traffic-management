import React, { useState } from 'react';
import { useLiveClock } from '../../hooks/useLiveClock';
import { useConnectionStore } from '../../store/connectionStore';
import { useUIStore } from '../../store/uiStore';
import { soundEffects } from '../../theme/soundEffects';
import {
  Sliders,
  BarChart2,
  Cpu,
  Terminal,
  Volume2,
  VolumeX,
  BookOpen,
  Radio,
  Server,
  Download,
  LayoutDashboard,
  Menu
} from 'lucide-react';
import { SystemGuideModal } from './SystemGuideModal';

export function TopNav() {
  const clock = useLiveClock();
  const { sumoStatus, fastApiStatus, mqttStatus } = useConnectionStore();
  const { activeWorkspace, setActiveWorkspace, toggleMobileDrawer } = useUIStore();
  const [isGuideOpen, setIsGuideOpen] = useState(false);
  const [isMuted, setIsMuted] = useState(soundEffects.isMuted());

  const handleToggleSound = () => {
    const muted = soundEffects.toggleMute();
    setIsMuted(muted);
    if (!muted) {
      soundEffects.playClick();
    }
  };

  const handleExportTelemetry = () => {
    soundEffects.playClick();
    const snapshot = {
      system: "City Traffic Manager (ITS Control Center)",
      timestamp: new Date().toISOString(),
      workspace: activeWorkspace,
      providers: {
        sumo: sumoStatus,
        api: fastApiStatus,
        mqtt: mqttStatus,
      },
    };
    const blob = new Blob([JSON.stringify(snapshot, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `its_traffic_telemetry_${Date.now()}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const navTabs = [
    { id: 'overview', label: 'Home (Overview)', icon: LayoutDashboard },
    { id: 'tactical', label: 'Simulation & Signals', icon: Sliders },
    { id: 'analytics', label: 'Trends & Forecasts', icon: BarChart2 },
    { id: 'agents', label: 'AI Engine (Technical)', icon: Cpu },
    { id: 'hardware', label: 'Hardware & Logs', icon: Terminal },
  ];

  return (
    <header className="h-16 border-b border-[#263548] bg-[#0F1720] px-3 sm:px-4 md:px-6 flex items-center justify-between sticky top-0 z-50 select-none">
      {/* Brand & System Title */}
      <div className="flex items-center space-x-2 sm:space-x-3">
        {/* Mobile Hamburger Drawer Toggle */}
        <button
          type="button"
          onClick={() => {
            soundEffects.playClick();
            toggleMobileDrawer();
          }}
          className="md:hidden p-1.5 rounded-lg border border-[#263548] bg-[#151F2D] hover:bg-[#192536] text-[#94A3B8] hover:text-[#E5E7EB] transition-colors"
          title="Open Control Console"
        >
          <Menu className="w-5 h-5 text-[#22B8CF]" />
        </button>

        <div className="flex items-center justify-center w-8 h-8 rounded-lg bg-[#192536] border border-[#263548] text-[#22B8CF] shrink-0">
          <Sliders className="w-4 h-4" />
        </div>
        <div>
          <div className="flex items-center space-x-2">
            <h1 className="font-semibold text-[#E5E7EB] text-sm md:text-base tracking-tight leading-tight">
              City Traffic Manager
            </h1>
            <span className="hidden sm:inline-flex text-[10px] font-mono px-2 py-0.5 rounded bg-[#192536] border border-[#263548] text-[#94A3B8]">
              TOC-HUB 01
            </span>
          </div>
          <p className="text-[11px] text-[#94A3B8] hidden sm:block">
            Smart Adaptive Traffic Signal System
          </p>
        </div>
      </div>

      {/* Navigation Tabs - Cyan Active Indicator */}
      <nav className="hidden lg:flex items-center space-x-1 bg-[#151F2D] p-1 rounded-lg border border-[#263548]">
        {navTabs.map((tab) => {
          const Icon = tab.icon;
          const isActive = activeWorkspace === tab.id;
          return (
            <button
              key={tab.id}
              onClick={() => {
                soundEffects.playClick();
                setActiveWorkspace(tab.id);
              }}
              className={`flex items-center space-x-1.5 px-3 py-1.5 rounded-md text-xs font-medium transition-colors ${
                isActive
                  ? 'bg-[#192536] text-[#22B8CF] border border-[#22B8CF]/40 shadow-sm'
                  : 'text-[#94A3B8] hover:text-[#E5E7EB] hover:bg-[#192536]/60'
              }`}
            >
              <Icon className="w-3.5 h-3.5" />
              <span>{tab.label}</span>
            </button>
          );
        })}
      </nav>

      {/* Operations & System Controls */}
      <div className="flex items-center space-x-2.5 sm:space-x-3">
        {/* System Provider Status Pill */}
        <div className="hidden 2xl:flex items-center space-x-2 text-xs bg-[#151F2D] px-2.5 py-1 rounded-lg border border-[#263548]">
          <span className="flex items-center space-x-1 text-[#94A3B8] text-[11px]">
            <Server className="w-3 h-3 text-[#22B8CF]" />
            <span>SUMO:</span>
            <strong className="text-[#22C55E] font-medium ml-0.5">{sumoStatus}</strong>
          </span>
          <span className="text-[#263548]">|</span>
          <span className="flex items-center space-x-1 text-[#94A3B8] text-[11px]">
            <Radio className="w-3 h-3 text-[#22B8CF]" />
            <span>FastAPI:</span>
            <strong className="text-[#22C55E] font-medium ml-0.5">{fastApiStatus}</strong>
          </span>
        </div>

        {/* Export Data Button */}
        <button
          onClick={handleExportTelemetry}
          className="hidden sm:flex items-center space-x-1.5 bg-[#151F2D] hover:bg-[#192536] text-[#94A3B8] hover:text-[#E5E7EB] px-2.5 py-1.5 rounded-lg border border-[#263548] text-xs transition-colors"
          title="Export Telemetry Log"
        >
          <Download className="w-3.5 h-3.5" />
          <span className="text-[11px]">Export</span>
        </button>

        {/* Audio Toggle */}
        <button
          onClick={handleToggleSound}
          className={`p-2 rounded-lg border text-xs transition-colors ${
            isMuted
              ? 'bg-[#151F2D] border-[#263548] text-[#64748B] hover:text-[#94A3B8]'
              : 'bg-[#192536] border-[#263548] text-[#22B8CF]'
          }`}
          title={isMuted ? 'Unmute Audio' : 'Mute Audio'}
        >
          {isMuted ? <VolumeX className="w-4 h-4" /> : <Volume2 className="w-4 h-4" />}
        </button>

        {/* Operations Guide Modal */}
        <button
          onClick={() => {
            soundEffects.playClick();
            setIsGuideOpen(true);
          }}
          className="flex items-center space-x-1.5 bg-[#151F2D] hover:bg-[#192536] text-[#E5E7EB] px-3 py-1.5 rounded-lg border border-[#263548] text-xs font-medium transition-colors"
        >
          <BookOpen className="w-3.5 h-3.5 text-[#22B8CF]" />
          <span className="hidden sm:inline text-[11px]">Operations Manual</span>
        </button>

        {/* Clock - Clean Secondary */}
        <div className="font-mono text-[#94A3B8] bg-[#151F2D] border border-[#263548] px-2.5 py-1 rounded-lg text-xs">
          {clock}
        </div>
      </div>

      <SystemGuideModal isOpen={isGuideOpen} onClose={() => setIsGuideOpen(false)} />
    </header>
  );
}
