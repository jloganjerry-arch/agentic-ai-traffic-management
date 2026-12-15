import React from 'react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { motion } from 'framer-motion';
import { DashboardShell } from './components/layout/DashboardShell';
import { useUIStore } from './store/uiStore';

import { OverviewPage } from './pages/OverviewPage';
import { LiveSimulationPage } from './pages/LiveSimulationPage';
import { AgentIntelligencePage } from './pages/AgentIntelligencePage';
import { TrafficAnalyticsPage } from './pages/TrafficAnalyticsPage';
import { SignalControlPage } from './pages/SignalControlPage';
import { HardwarePage } from './pages/HardwarePage';
import { ScenarioPage } from './pages/ScenarioPage';
import { ExperimentsPage } from './pages/ExperimentsPage';
import { SettingsPage } from './pages/SettingsPage';

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: 1,
      refetchOnWindowFocus: false,
    },
  },
});

const PAGE_COMPONENTS = {
  overview: OverviewPage,
  simulation: LiveSimulationPage,
  agents: AgentIntelligencePage,
  analytics: TrafficAnalyticsPage,
  signals: SignalControlPage,
  hardware: HardwarePage,
  scenarios: ScenarioPage,
  experiments: ExperimentsPage,
  settings: SettingsPage,
};

function DashboardContent() {
  const activeWorkspace = useUIStore((state) => state.activeWorkspace);
  const ActivePage = PAGE_COMPONENTS[activeWorkspace] || OverviewPage;

  return (
    <motion.div
      key={activeWorkspace}
      initial={{ opacity: 0, y: 4 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.15, ease: 'easeOut' }}
    >
      <ActivePage />
    </motion.div>
  );
}

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <DashboardShell>
        <DashboardContent />
      </DashboardShell>
    </QueryClientProvider>
  );
}
