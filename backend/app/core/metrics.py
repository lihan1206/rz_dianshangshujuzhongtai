from prometheus_client import Counter, Histogram, Gauge, generate_latest

REQUEST_COUNT = Counter("app_http_requests_total", "HTTP请求总数", ["method", "path", "status"])
REQUEST_LATENCY = Histogram("app_http_request_duration_seconds", "HTTP请求耗时", ["method", "path"])
ETL_RUN_COUNT = Counter("app_etl_runs_total", "ETL任务执行次数", ["job_name", "status"])
ETL_DURATION = Histogram("app_etl_duration_seconds", "ETL任务执行耗时", ["job_name", "status"])
ETL_RECORDS_PROCESSED = Counter("app_etl_records_processed_total", "ETL处理记录总数", ["job_name", "type"])
ETL_ERROR_RECORDS = Counter("app_etl_error_records_total", "ETL错误记录总数", ["job_name", "error_type"])
DATA_QUALITY_ISSUES = Counter("app_data_quality_issues_total", "数据质量问题总数", ["issue_type", "job_name"])
ACTIVE_USERS = Gauge("app_active_users", "活跃用户数")
TOTAL_ORDERS = Gauge("app_total_orders", "总订单数")
TOTAL_SALES_AMOUNT = Gauge("app_total_sales_amount", "总销售额")
API_ERROR_RATE = Gauge("app_api_error_rate", "API错误率")
DATABASE_CONNECTIONS = Gauge("app_database_connections", "数据库连接数")
SCHEDULER_TASKS_RUNNING = Gauge("app_scheduler_tasks_running", "调度器运行中任务数")


def render_metrics() -> bytes:
    return generate_latest()
