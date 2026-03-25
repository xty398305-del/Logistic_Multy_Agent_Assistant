import { useEffect } from 'react';
import type { TrackingEvent } from '../types';

interface Props {
  events: TrackingEvent[];
  onClose: () => void;
}

export default function TrackingTimeline({ events, onClose }: Props) {
  // Close on Escape key
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onClose();
    };
    document.addEventListener('keydown', handleKeyDown);
    return () => document.removeEventListener('keydown', handleKeyDown);
  }, [onClose]);

  return (
    <div
      className="fixed inset-0 bg-black/40 flex items-center justify-center z-50"
      onClick={(e) => { if (e.target === e.currentTarget) onClose(); }}
    >
      <div className="bg-white rounded-2xl shadow-xl w-full max-w-lg max-h-[80vh] overflow-hidden">
        <div className="flex items-center justify-between px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-semibold text-gray-900">📍 物流轨迹</h3>
          <button onClick={onClose} className="text-gray-400 hover:text-gray-600 text-xl">✕</button>
        </div>
        <div className="p-6 overflow-y-auto max-h-[60vh]">
          {events.length === 0 ? (
            <p className="text-gray-500 text-sm text-center py-8">暂无轨迹信息</p>
          ) : (
            <div className="relative">
              {/* Vertical line */}
              <div className="absolute left-3 top-2 bottom-2 w-0.5 bg-gray-200" />

              {events.slice().reverse().map((event, idx) => (
                <div key={idx} className="relative flex gap-4 pb-6 last:pb-0">
                  {/* Dot */}
                  <div className={`w-6 h-6 rounded-full border-2 flex items-center justify-center shrink-0 z-10 ${
                    idx === 0
                      ? 'border-blue-500 bg-blue-500'
                      : 'border-gray-300 bg-white'
                  }`}>
                    {idx === 0 && <div className="w-2 h-2 rounded-full bg-white" />}
                  </div>

                  {/* Content */}
                  <div className="flex-1 -mt-0.5">
                    <p className={`text-sm font-medium ${idx === 0 ? 'text-blue-700' : 'text-gray-700'}`}>
                      {event.description}
                    </p>
                    <p className="text-xs text-gray-500 mt-0.5">
                      {event.location} · {event.timestamp}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}