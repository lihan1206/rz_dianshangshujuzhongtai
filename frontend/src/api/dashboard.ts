import client from "./client";
import type {
  DistributionItem,
  FunnelData,
  OrderItem,
  Overview,
  TrendItem
} from "../types";

interface FilterParams {
  start_date?: string;
  end_date?: string;
  platform?: string;
}

function withFilters(params: FilterParams) {
  return {
    start_date: params.start_date,
    end_date: params.end_date,
    platform: params.platform ?? "all"
  };
}

export async function fetchOverview(params: FilterParams): Promise<Overview> {
  const response = await client.get<Overview>("/api/dashboard/overview", { params: withFilters(params) });
  return response.data;
}

export async function fetchTrend(params: FilterParams): Promise<TrendItem[]> {
  const response = await client.get<TrendItem[]>("/api/dashboard/trend", { params: withFilters(params) });
  return response.data;
}

export async function fetchCategoryDistribution(params: FilterParams): Promise<DistributionItem[]> {
  const response = await client.get<DistributionItem[]>("/api/dashboard/category-distribution", {
    params: withFilters(params)
  });
  return response.data;
}

export async function fetchPlatformDistribution(params: FilterParams): Promise<DistributionItem[]> {
  const response = await client.get<DistributionItem[]>("/api/dashboard/platform-distribution", {
    params: withFilters(params)
  });
  return response.data;
}

export async function fetchFunnel(params: FilterParams): Promise<FunnelData> {
  const response = await client.get<FunnelData>("/api/dashboard/funnel", { params: withFilters(params) });
  return response.data;
}

export async function fetchOrders(params: FilterParams): Promise<OrderItem[]> {
  const response = await client.get<OrderItem[]>("/api/dashboard/orders", {
    params: { ...withFilters(params), limit: 20 }
  });
  return response.data;
}
