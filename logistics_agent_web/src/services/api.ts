import axios, { AxiosError } from 'axios';
import type { ChatResponse, OrderListResponse, TrackingData } from '../types';

const api = axios.create({ baseURL: '/api' });

// ── Unified error handling ──────────────────────────────────────────────

export interface ApiError {
  message: string;
  status?: number;
  detail?: string;
}

/**
 * Extract a user-friendly error message from an unknown caught value.
 * Works with AxiosError, standard Error, and arbitrary values.
 */
export function extractApiError(err: unknown): ApiError {
  if (err instanceof AxiosError) {
    const status = err.response?.status;
    const data = err.response?.data;
    // Support unified ErrorResponse { code, message, detail, request_id }
    const message =
      typeof data?.message === 'string'
        ? data.message
        : typeof data?.detail === 'string'
          ? data.detail
          : err.message;
    return {
      message: message || '请求失败，请稍后重试',
      status,
      detail: data?.detail ?? data?.message,
    };
  }
  if (err instanceof Error) {
    return { message: err.message };
  }
  return { message: '未知错误，请稍后重试' };
}

// ── API functions ───────────────────────────────────────────────────────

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