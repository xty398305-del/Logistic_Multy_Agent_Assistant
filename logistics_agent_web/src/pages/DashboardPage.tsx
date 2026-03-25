import { useState, useEffect } from 'react';
import OrderCard from '../components/OrderCard';
import TrackingTimeline from '../components/TrackingTimeline';
import { fetchOrders, fetchTracking, extractApiError } from '../services/api';
import type { OrderSummary, TrackingEvent } from '../types';

interface MetricCard {
  label: string;
  value: number;
  icon: string;
  color: string;
}

export default function DashboardPage() {
  const [orders, setOrders] = useState<OrderSummary[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [trackingEvents, setTrackingEvents] = useState<TrackingEvent[] | null>(null);

  const loadOrders = () => {
    setLoading(true);
    setError('');
    fetchOrders()
      .then((data) => setOrders(data.items))
      .catch((err: unknown) => {
        setOrders([]);
        setError(extractApiError(err).message);
      })
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadOrders();
  }, []);

  const metrics: MetricCard[] = [
    { label: '全部订单', value: orders.length, icon: '📦', color: 'bg-blue-50 text-blue-700' },
    { label: '运输中',   value: orders.filter((o) => o.status === 'in_transit').length, icon: '🚚', color: 'bg-yellow-50 text-yellow-700' },
    { label: '已签收',   value: orders.filter((o) => o.status === 'delivered').length, icon: '✅', color: 'bg-green-50 text-green-700' },
    { label: '待处理',   value: orders.filter((o) => o.status === 'pending').length, icon: '⏳', color: 'bg-gray-50 text-gray-700' },
  ];

  const handleTrack = async (orderId: string) => {
    try {
      const data = await fetchTracking(orderId);
      setTrackingEvents(data.events);
    } catch {
      setTrackingEvents([]);
    }
  };

  return (
    <div className="flex flex-col h-full overflow-y-auto">
      {/* Header */}
      <header className="px-6 py-4 border-b border-gray-200 bg-white">
        <h2 className="text-lg font-semibold text-gray-900">运单看板</h2>
        <p className="text-xs text-gray-500">查看所有运单状态概览</p>
      </header>

      <div className="p-6 space-y-6">
        {/* Metric cards */}
        <div className="grid grid-cols-4 gap-4">
          {metrics.map((m) => (
            <div key={m.label} className="bg-white rounded-xl border border-gray-200 p-5 flex items-center gap-4">
              <div className={`w-12 h-12 rounded-xl flex items-center justify-center text-xl ${m.color}`}>
                {m.icon}
              </div>
              <div>
                <p className="text-2xl font-bold text-gray-900">{m.value}</p>
                <p className="text-xs text-gray-500">{m.label}</p>
              </div>
            </div>
          ))}
        </div>

        {/* Order table */}
        <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
          <div className="px-6 py-4 border-b border-gray-200">
            <h3 className="text-sm font-semibold text-gray-900">运单列表</h3>
          </div>
          {loading ? (
            <div className="p-12 text-center text-gray-400">加载中...</div>
          ) : error ? (
            <div className="p-12 text-center">
              <p className="text-red-500 text-sm mb-3">⚠️ {error}</p>
              <button onClick={loadOrders} className="text-sm text-blue-600 hover:text-blue-800 font-medium">
                重试
              </button>
            </div>
          ) : orders.length === 0 ? (
            <div className="p-12 text-center text-gray-400">暂无运单数据</div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead>
                  <tr className="bg-gray-50 text-left">
                    <th className="px-4 py-3 text-xs font-medium text-gray-500 uppercase">客户单号</th>
                    <th className="px-4 py-3 text-xs font-medium text-gray-500 uppercase">运单号</th>
                    <th className="px-4 py-3 text-xs font-medium text-gray-500 uppercase">渠道</th>
                    <th className="px-4 py-3 text-xs font-medium text-gray-500 uppercase">目的地</th>
                    <th className="px-4 py-3 text-xs font-medium text-gray-500 uppercase">重量</th>
                    <th className="px-4 py-3 text-xs font-medium text-gray-500 uppercase">状态</th>
                    <th className="px-4 py-3 text-xs font-medium text-gray-500 uppercase">创建日期</th>
                    <th className="px-4 py-3 text-xs font-medium text-gray-500 uppercase">操作</th>
                  </tr>
                </thead>
                <tbody>
                  {orders.map((order) => (
                    <OrderCard key={order.systemnumber} order={order} onTrack={handleTrack} />
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>

      {/* Tracking modal */}
      {trackingEvents !== null && (
        <TrackingTimeline events={trackingEvents} onClose={() => setTrackingEvents(null)} />
      )}
    </div>
  );
}
