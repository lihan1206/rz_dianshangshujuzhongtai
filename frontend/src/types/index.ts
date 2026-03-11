export interface UserInfo {
  username: string;
  role: string;
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
  user: UserInfo;
}

export interface Overview {
  total_sales: number;
  total_orders: number;
  avg_order_amount: number;
  unique_users: number;
}

export interface TrendItem {
  date: string;
  sales: number;
  orders: number;
}

export interface DistributionItem {
  name: string;
  value: number;
}

export interface FunnelData {
  browse: number;
  add_to_cart: number;
  order_submit: number;
  paid: number;
}

export interface OrderItem {
  order_no: string;
  platform: string;
  product_name: string;
  category_name: string;
  amount: number;
  status: string;
  created_at: string;
}

export interface DataSource {
  id: number;
  name: string;
  platform: string;
  endpoint: string;
  schedule_cron: string;
  status: string;
  remark?: string;
  created_at: string;
}

export interface DataSourcePayload {
  name: string;
  platform: string;
  endpoint: string;
  schedule_cron: string;
  status: string;
  remark?: string;
}

export interface EtlJob {
  id: number;
  job_name: string;
  mode: string;
  status: string;
  started_at: string;
  finished_at?: string;
  total_input: number;
  total_output: number;
  error_count: number;
  quality_report: Record<string, unknown>;
  message?: string;
}

export interface LayerOverview {
  ods_count: number;
  dwd_count: number;
  dws_count: number;
  ads_count: number;
  active_sources: number;
}

export interface QualityReport {
  job_name?: string;
  status?: string;
  started_at?: string;
  finished_at?: string;
  quality_report: Record<string, unknown>;
  message?: string;
}

export interface AlertItem {
  level: "critical" | "warning";
  job_name: string;
  time: string;
  message: string;
}
