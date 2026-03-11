import client from "./client";
import type { DataSource, DataSourcePayload } from "../types";

export async function fetchDataSources(): Promise<DataSource[]> {
  const response = await client.get<DataSource[]>("/api/data-sources");
  return response.data;
}

export async function createDataSource(payload: DataSourcePayload): Promise<DataSource> {
  const response = await client.post<DataSource>("/api/data-sources", payload);
  return response.data;
}

export async function deleteDataSource(id: number): Promise<void> {
  await client.delete(`/api/data-sources/${id}`);
}
