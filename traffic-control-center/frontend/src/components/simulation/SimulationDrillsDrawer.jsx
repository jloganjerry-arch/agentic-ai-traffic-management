import React, { useState } from 'react';
import { ScenarioInjectorPanel } from './ScenarioInjectorPanel';
import { EmergencyCorridorPanel } from '../emergency/EmergencyCorridorPanel';
import { SignalGrid } from '../signals/SignalGrid';
import { 
  Sliders, 
  FlaskConical, 
  ChevronDown, 
  ChevronUp, 
  ShieldAlert, 
  TrafficCone, 
  Sparkles, 
  Zap,
  Layers
} from 'lucide-react';

/**
 * SimulationDrillsDrawer - Expandable Drawer for Simulation Testing & Advanced Engineering Tuning.
 * Neatly conceals developer/test controls from the primary police operational view,
 * while allowing instant 1-click access when training drills or timing adjustments are required.
 */
export function SimulationDrillsDrawer() {
  const [isOpen, setIsOpen] = useState(false);
  const [activeTab, setActiveTab] = useState('scenarios'); // 'scenarios' | 'glide' | 'emergency'

  return (
    <div className="rounded-2xl border border-slate-800/90 bg-slate-950/80 backdrop-blur shadow-xl overflow-hidden font-mono select-none transition-all">
      {/* Header / Click-to-Toggle Bar */}
      <div
        onClick={() => setIsOpen(!isOpen)}
        className="px-4 py-3 bg-gradient-to-r from-slate-900/90 via-slate-900/60 to-slate-950/90 hover:bg-slate-900 flex items-center justify-between cursor-pointer transition border-b border-transparent group"
      >
        <div className="flex items-center space-x-3">
          <div className="p-2 rounded-xl bg-purple-500/10 border border-purple-500/30 text-purple-400 group-hover:text-purple-300 group-hover:border-purple-400/50 transition">
            <FlaskConical className="w-4 h-4 animate-pulse" />
          </div>
          <div>
            <div className="flex items-center space-x-2">
              <h3 className="text-xs font-bold text-slate-200 uppercase tracking-wider">
                Simulation Drills & Advanced Signal Tuning
              </h3>
              <span className="text-[9px] font-mono px-2 py-0.5 rounded-full bg-purple-950/80 text-purple-300 border border-purple-800">
                TRAINING & ENGINEERING DRAWER
              </span>
            </div>
            <p className="text-[10px] text-slate-400 font-sans mt-0.5">
              Inject stress scenarios (Rush Hour, Stalled Vehicle, Weather) & tune GLIDE algorithmic split times
            </p>
          </div>
        </div>

        <div className="flex items-center space-x-3">
          <span className="text-[10px] text-slate-400 font-bold uppercase hidden sm:inline">
            {isOpen ? 'Click to Collapse' : 'Click to Expand Tools'}
          </span>
          <div className="p-1.5 rounded-lg bg-slate-800 text-slate-300 group-hover:text-white transition">
            {isOpen ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
          </div>
        </div>
      </div>

      {/* Expandable Content Area */}
      {isOpen && (
        <div className="p-4 border-t border-slate-800/80 bg-slate-950/90 space-y-4 animate-fade-in">
          {/* Tab Navigation */}
          <div className="flex flex-wrap items-center gap-2 border-b border-slate-800/80 pb-3">
            <button
              type="button"
              onClick={() => setActiveTab('scenarios')}
              className={`px-3 py-1.5 rounded-xl text-xs font-bold font-mono transition flex items-center space-x-2 cursor-pointer ${
                activeTab === 'scenarios'
                  ? 'bg-purple-950/70 border border-purple-500/60 text-purple-200 shadow-[0_0_12px_rgba(168,85,247,0.25)]'
                  : 'bg-slate-900 text-slate-400 hover:text-slate-200 border border-slate-800'
              }`}
            >
              <Zap className="w-3.5 h-3.5 text-purple-400" />
              <span>Stress Scenarios (Rush Hour / Accident / Weather)</span>
            </button>

            <button
              type="button"
              onClick={() => setActiveTab('glide')}
              className={`px-3 py-1.5 rounded-xl text-xs font-bold font-mono transition flex items-center space-x-2 cursor-pointer ${
                activeTab === 'glide'
                  ? 'bg-cyan-950/70 border border-cyan-500/60 text-cyan-200 shadow-[0_0_12px_rgba(6,182,212,0.25)]'
                  : 'bg-slate-900 text-slate-400 hover:text-slate-200 border border-slate-800'
              }`}
            >
              <Sliders className="w-3.5 h-3.5 text-cyan-400" />
              <span>GLIDE Phasing & Dynamic Slider Controls</span>
            </button>

            <button
              type="button"
              onClick={() => setActiveTab('emergency')}
              className={`px-3 py-1.5 rounded-xl text-xs font-bold font-mono transition flex items-center space-x-2 cursor-pointer ${
                activeTab === 'emergency'
                  ? 'bg-rose-950/70 border border-rose-500/60 text-rose-200 shadow-[0_0_12px_rgba(244,63,94,0.25)]'
                  : 'bg-slate-900 text-slate-400 hover:text-slate-200 border border-slate-800'
              }`}
            >
              <ShieldAlert className="w-3.5 h-3.5 text-rose-400" />
              <span>Dedicated Emergency Corridor Dispatcher</span>
            </button>
          </div>

          {/* Tab Panes */}
          <div className="pt-1">
            {activeTab === 'scenarios' && <ScenarioInjectorPanel />}
            {activeTab === 'glide' && <SignalGrid />}
            {activeTab === 'emergency' && <EmergencyCorridorPanel />}
          </div>
        </div>
      )}
    </div>
  );
}
