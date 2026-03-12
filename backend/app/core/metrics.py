from prometheus_client import Counter, Gauge, Histogram, generate_latest

REQUEST_COUNT = Counter("app_http_requests_total", "HTTP请求总数", ["method", "path", "status"])
REQUEST_LATENCY = Histogram("app_http_request_duration_seconds", "HTTP请求耗时", ["method", "path"])
ETL_RUN_COUNT = Counter("app_etl_runs_total", "ETL任务执行次数", ["job_name", "status"])

DB_CONNECTIONS = Gauge("app_db_connections", "数据库连接数", ["state"])
DB_QUERY_DURATION = Histogram("app_db_query_duration_seconds", "数据库查询耗时", ["operation"])

BUSINESS_ORDERS_TOTAL = Gauge("app_business_orders_total", "订单总数")
BUSINESS_ORDERS_AMOUNT = Gauge("app_business_orders_amount", "订单总金额")
BUSINESS_ETL_PENDING = Gauge("app_etl_pending_count", "待处理ETL任务数")
BUSINESS_DATA_SOURCES = Gauge("app_data_sources_count", "数据源数量")

ACTIVE_REQUESTS = Gauge("app_active_requests", "当前活跃请求数")


def render_metrics() -> bytes:
    return generate_latest()
