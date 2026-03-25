import axios from 'axios';
import type { ChatResponse, OrderListResponse, TrackingData } from '../types';

const api = axios.create({ baseURL: '/api' });

/** Send a chat message to the agent */
export async function sendMessage(message: string, sessionId?: string): Promise<ChatResponse> {
  const { data } = await api.post<ChatResponse>('/chat', { message, session_id: sessionId });
  return data;
}

/** Fetch paginated order list */
export async function fetchOrders(page = 1, pageSize = 20): Promise<OrderListResponse> {
  const { data } = await api.get<OrderListResponse>('/orders', {
    params: { page, page_size: pageSize },
  });
  return data;
}

/** Fetch tracking data for a specific order */
export async function fetchTracking(orderId: string): Promise<TrackingData> {
  const { data } = await api.get<TrackingData>(`/orders/${orderId}/tracking`);
  return data;
}
