import type { OrderSummary } from '../types';
import { STATUS_CONFIG } from '../types';

interface Props {
  order: OrderSummary;
  onTrack?: (orderId: string) => void;
}

export default function OrderCard({ order, onTrack }: Props) {
  const statusCfg = STATUS_CONFIG[order.status] ?? STATUS_CONFIG.pending;

  return (
    <tr className="border-b border-gray-100 hover:bg-gray-50 transition-colors">
      <td className="px-4 py-3 text-sm font-medium text-gray-900">{order.customernumber}</td>
      <td className="px-4 py-3 text-sm text-gray-600">{order.waybillnumber}</td>
      <td className="px-4 py-3 text-sm text-gray-600">{order.channelid}</td>
      <td className="px-4 py-3 text-sm text-gray-600">{order.countrycode}</td>
      <td className="px-4 py-3 text-sm text-gray-600">{order.forecastweight} kg</td>
      <td className="px-4 py-3">
        <span className={`inline-flex px-2.5 py-0.5 rounded-full text-xs font-medium ${statusCfg.bg} ${statusCfg.color}`}>
          {statusCfg.label}
        </span>
      </td>
      <td className="px-4 py-3 text-sm text-gray-500">{order.createtime?.slice(0, 10)}</td>
      <td className="px-4 py-3">
        <button
          onClick={() => onTrack?.(order.customernumber)}
          className="text-xs text-blue-600 hover:text-blue-800 font-medium"
        >
          追踪
        </button>
      </td>
    </tr>
  );
}
