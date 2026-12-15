import React from 'react';
import { SidebarNav } from './SidebarNav';
import { TopBar } from './TopBar';
import { SystemGuideModal } from './SystemGuideModal';
import { useHeartbeatWebSocket } from '../../hooks/useHeartbeatWebSocket';
import { useUIStore } from '../../store/uiStore';

export function DashboardShell({ children }) {
  useHeartbeatWebSocket();
  const { isGuideOpen, setGuideOpen } = useUIStore();

  return (
    <div className="h-screen bg-[#11161D] text-[#F3F4F6] flex overflow-hidden font-sans">
      <SidebarNav />

      <div className="flex-1 flex flex-col min-w-0 h-full overflow-hidden">
        <TopBar />
        <main className="flex-1 overflow-y-auto overflow-x-hidden p-4 md:p-6">
          <div className="max-w-[1600px] w-full mx-auto space-y-6">
            {children}
          </div>
        </main>
      </div>

      <SystemGuideModal isOpen={isGuideOpen} onClose={() => setGuideOpen(false)} />
    </div>
  );
}
