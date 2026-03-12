from prometheus_client import Counter, Histogram, Gauge, generate_latest, Info

# HTTP 请求指标
REQUEST_COUNT = Counter("app_http_requests_total", "HTTP请求总数", ["method", "path", "status"])
REQUEST_LATENCY = Histogram("app_http_request_duration_seconds", "HTTP请求耗时", ["method", "path"])

# ETL 任务指标
ETL_RUN_COUNT = Counter("app_etl_runs_total", "ETL任务执行次数", ["job_name", "status"])
ETL_RUN_DURATION = Histogram("app_etl_run_duration_seconds", "ETL任务执行耗时", ["job_name"])
ETL_RECORDS_PROCESSED = Counter("app_etl_records_processed_total", "ETL处理记录数", ["job_name", "operation"])
ETL_QUALITY_ISSUES = Counter("app_etl_quality_issues_total", "ETL数据质量问题数", ["job_name", "issue_type"])

# 数据库连接池指标
DB_CONNECTIONS = Gauge("app_db_connections", "数据库连接数", ["state"])

# 应用信息
APP_INFO = Info("app_info", "应用信息")

# 业务指标
ACTIVE_USERS = Gauge("app_active_users", "活跃用户数量")
TOTAL_ORDERS = Gauge("app_total_orders", "订单总数")
TOTAL_SALES = Gauge("app_total_sales_amount", "总销售额")
DATA_SOURCE_STATUS = Gauge("app_data_source_status", "数据源状态", ["source_name"])


def render_metrics() -> bytes:
    return generate_latest()
