import React from 'react';
import { createPortal } from 'react-dom';
import { X, Car, Gauge, Navigation, Compass, Clock, MapPin } from 'lucide-react';
import { StatusBadge } from '../layout/StatusBadge';

export function VehicleDetailModal({ vehicle, onClose }) {
  if (!vehicle) return null;

  const {
    id = 'veh_unknown',
    speed_kmh = 0,
    waiting_time_s = 0,
    vehicle_type = 'sedan',
    direction = 'North',
    lane_id = 'lane_1',
    status = 'Moving',
    x = 0,
    y = 0,
    angle = 0,
  } = vehicle;

  return createPortal(
    <div
      className="fixed inset-0 z-[9999] flex items-center justify-center p-4 bg-black/70 backdrop-blur-sm"
      onClick={onClose}
    >
      <div
        className="bg-[#171E28] border border-[#273242] rounded-xl p-5 w-full max-w-md shadow-xl space-y-4 text-[#F3F4F6]"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-center justify-between border-b border-[#273242] pb-3">
          <div className="flex items-center gap-2.5">
            <div className="p-2 rounded-lg bg-[#1E2734] border border-[#273242] text-[#60A5FA]">
              <Car className="w-4 h-4" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h3 className="text-sm font-semibold font-mono text-[#F3F4F6]">{id}</h3>
                <StatusBadge variant={status === 'Queued' ? 'warning' : 'success'}>
                  {status}
                </StatusBadge>
              </div>
              <p className="text-[11px] text-[#9CA3AF]">SUMO TraCI Vehicle Telemetry</p>
            </div>
          </div>
          <button
            type="button"
            onClick={onClose}
            className="p-1.5 rounded-lg hover:bg-[#1E2734] text-[#9CA3AF] hover:text-[#F3F4F6] transition-colors"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        <div className="grid grid-cols-2 gap-3 text-xs">
          <div className="bg-[#11161D] p-3 rounded-lg border border-[#273242]">
            <span className="text-[#9CA3AF] text-[11px] flex items-center gap-1.5 mb-1">
              <Gauge className="w-3.5 h-3.5 text-[#60A5FA]" />
              <span>Speed</span>
            </span>
            <span className="text-base font-mono font-semibold text-[#F3F4F6]">
              {speed_kmh} <span className="text-xs text-[#6B7280] font-normal">km/h</span>
            </span>
          </div>

          <div className="bg-[#11161D] p-3 rounded-lg border border-[#273242]">
            <span className="text-[#9CA3AF] text-[11px] flex items-center gap-1.5 mb-1">
              <Navigation className="w-3.5 h-3.5 text-[#22C55E]" />
              <span>Approach</span>
            </span>
            <span className="text-sm font-mono font-semibold text-[#22C55E]">{direction}</span>
          </div>

          <div className="bg-[#11161D] p-3 rounded-lg border border-[#273242]">
            <span className="text-[#9CA3AF] text-[11px] flex items-center gap-1.5 mb-1">
              <MapPin className="w-3.5 h-3.5 text-[#60A5FA]" />
              <span>Lane Segment</span>
            </span>
            <span className="text-xs font-mono font-semibold text-[#F3F4F6]">{lane_id}</span>
          </div>

          <div className="bg-[#11161D] p-3 rounded-lg border border-[#273242]">
            <span className="text-[#9CA3AF] text-[11px] flex items-center gap-1.5 mb-1">
              <Clock className="w-3.5 h-3.5 text-[#F59E0B]" />
              <span>Wait Time</span>
            </span>
            <span className="text-sm font-mono font-semibold text-[#F59E0B]">
              {waiting_time_s} <span className="text-xs text-[#6B7280] font-normal">s</span>
            </span>
          </div>
        </div>

        <div className="bg-[#11161D] p-3 rounded-lg border border-[#273242] space-y-2 text-xs">
          <div className="flex justify-between items-center text-[11px]">
            <span className="text-[#9CA3AF] flex items-center gap-1">
              <Compass className="w-3.5 h-3.5 text-[#60A5FA]" />
              <span>Heading Angle</span>
            </span>
            <span className="font-mono text-[#F3F4F6]">{angle}°</span>
          </div>
          <div className="flex justify-between items-center text-[11px]">
            <span className="text-[#9CA3AF]">Planned Maneuver</span>
            <span className="font-mono text-[#60A5FA]">
              {vehicle.maneuver_label || vehicle.maneuver || 'Straight'}
            </span>
          </div>
          <div className="flex justify-between items-center text-[11px]">
            <span className="text-[#9CA3AF]">Coordinates (X, Y)</span>
            <span className="font-mono text-[#F3F4F6]">
              ({typeof x === 'number' ? x.toFixed(1) : x}, {typeof y === 'number' ? y.toFixed(1) : y})
            </span>
          </div>
          <div className="flex justify-between items-center text-[11px]">
            <span className="text-[#9CA3AF]">Vehicle Type</span>
            <span className="font-mono text-[#F3F4F6] capitalize">{vehicle_type}</span>
          </div>
        </div>

        <button
          type="button"
          onClick={onClose}
          className="w-full py-2 rounded-lg bg-[#1E2734] hover:bg-[#273242] border border-[#273242] text-[#F3F4F6] text-xs font-medium transition-colors"
        >
          Close Inspector
        </button>
      </div>
    </div>,
    document.body
  );
}
