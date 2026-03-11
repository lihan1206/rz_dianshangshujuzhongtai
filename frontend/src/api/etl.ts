import client from "./client";
import type { AlertItem, EtlJob, LayerOverview, QualityReport } from "../types";

export async function runEtl(mode: "full" | "incremental"): Promise<EtlJob> {
  const response = await client.post<EtlJob>("/api/etl/run", { mode });
  return response.data;
}

export async function runCollect(dataSourceId: number): Promise<EtlJob> {
  const response = await client.post<EtlJob>(`/api/etl/collect/${dataSourceId}`);
  return response.data;
}

export async function fetchEtlJobs(): Promise<EtlJob[]> {
  const response = await client.get<EtlJob[]>("/api/etl/jobs", { params: { limit: 30 } });
  return response.data;
}

export async function fetchLayerOverview(): Promise<LayerOverview> {
  const response = await client.get<LayerOverview>("/api/etl/layers-overview");
  return response.data;
}

export async function fetchLatestQuality(): Promise<QualityReport> {
  const response = await client.get<QualityReport>("/api/etl/quality-latest");
  return response.data;
}

export async function fetchAlerts(): Promise<AlertItem[]> {
  const response = await client.get<{ alerts: AlertItem[] }>("/api/monitor/alerts");
  return response.data.alerts;
}
