/** Chat message from user or agent */
export interface ChatMessage {
  id: string;
  role: 'user' | 'agent';
  content: string;
  timestamp: Date;
}

/** Chat API request / response */
export interface ChatRequest {
  message: string;
  session_id?: string;
}

export interface ChatResponse {
  response: string;
  session_id: string;
}

/** Order summary for dashboard */
export interface OrderSummary {
  systemnumber: string;
  customernumber: string;
  waybillnumber: string;
  channelid: string;
  countrycode: string;
  status: string;
  forecastweight: string;
  consigneename?: string;
  consigneecity?: string;
  createtime: string;
}

export interface OrderListResponse {
  total: number;
  page: number;
  page_size: number;
  items: OrderSummary[];
}

/** Tracking event */
export interface TrackingEvent {
  timestamp: string;
  location: string;
  status: string;
  description: string;
}

export interface TrackingData {
  order_number: string;
  waybill_number: string;
  current_status: string;
  events: TrackingEvent[];
}

/** Status badge color mapping */
export const STATUS_CONFIG: Record<string, { label: string; color: string; bg: string }> = {
  pending:          { label: '待处理',   color: 'text-gray-700',   bg: 'bg-gray-100' },
  picked_up:        { label: '已揽收',   color: 'text-blue-700',   bg: 'bg-blue-100' },
  in_transit:       { label: '运输中',   color: 'text-yellow-700', bg: 'bg-yellow-100' },
  customs_clearing: { label: '清关中',   color: 'text-orange-700', bg: 'bg-orange-100' },
  delivered:        { label: '已签收',   color: 'text-green-700',  bg: 'bg-green-100' },
  error:            { label: '异常',     color: 'text-red-700',    bg: 'bg-red-100' },
};
