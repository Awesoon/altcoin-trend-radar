import type { Kline, RadarItem } from "../types/radar";

const API_BASE = import.meta.env.VITE_API_BASE ?? "http://localhost:8000";

async function request<T>(path: string): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`);
  if (!response.ok) {
    const errorText = await response.text();
    throw new Error(errorText || `Request failed with ${response.status}`);
  }
  return response.json() as Promise<T>;
}

export async function fetchRadar(): Promise<RadarItem[]> {
  const data = await request<{ items: RadarItem[] }>("/api/radar");
  return data.items;
}

export async function fetchSymbol(symbol: string): Promise<RadarItem> {
  return request<RadarItem>(`/api/symbols/${symbol}`);
}

export async function fetchKlines(symbol: string, interval = "4h"): Promise<Kline[]> {
  const data = await request<{ items: Kline[] }>(`/api/symbols/${symbol}/klines?interval=${interval}`);
  return data.items;
}
