import client from "./client";
import type { LoginResponse } from "../types";

export async function loginApi(username: string, password: string): Promise<LoginResponse> {
  const response = await client.post<LoginResponse>("/api/auth/login", { username, password });
  return response.data;
}
