from prometheus_client import Counter, Histogram, generate_latest

REQUEST_COUNT = Counter("app_http_requests_total", "HTTP请求总数", ["method", "path", "status"])
REQUEST_LATENCY = Histogram("app_http_request_duration_seconds", "HTTP请求耗时", ["method", "path"])
ETL_RUN_COUNT = Counter("app_etl_runs_total", "ETL任务执行次数", ["job_name", "status"])


def render_metrics() -> bytes:
    return generate_latest()
