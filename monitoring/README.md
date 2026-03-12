# 监控告警系统配置说明

## 架构概览

本监控系统基于 Prometheus + Grafana 构建，用于监控电商数据中台可视化分析平台的各项指标。

## 配置文件

### 1. Prometheus 配置 (prometheus.yml)

**文件位置**: `monitoring/prometheus.yml`

**主要配置**:
- **全局配置**: 15秒采集间隔，15秒评估间隔
- **告警管理器**: 预留 AlertManager 配置接口
- **采集目标**:
  - `backend:8000` - 后端服务 (15秒间隔)
  - `prometheus:9090` - Prometheus 自身
  - `grafana:3000` - Grafana 面板
  - `db:3306` - MySQL 数据库 (需部署 mysqld_exporter)
  - `frontend:80` - 前端服务

### 2. 告警规则 (alert_rules.yml)

**文件位置**: `monitoring/alert_rules.yml`

**告警分类**:

#### 服务可用性告警
| 告警名称 | 严重程度 | 描述 |
|---------|---------|------|
| BackendServiceDown | critical | 后端服务不可用 |
| PrometheusDown | critical | Prometheus 服务不可用 |
| GrafanaDown | warning | Grafana 面板不可用 |

#### HTTP 性能告警
| 告警名称 | 严重程度 | 触发条件 |
|---------|---------|---------|
| HighHttp5xxErrorRate | critical | 5xx 错误率 > 5% |
| HighHttp4xxErrorRate | warning | 4xx 错误率 > 10% |
| HighHttpLatency | warning | P95 延迟 > 2秒 |

#### ETL 任务告警
| 告警名称 | 严重程度 | 触发条件 |
|---------|---------|---------|
| EtlTaskFailureDetected | warning | 10分钟内出现失败任务 |
| EtlTaskConsecutiveFailures | critical | 30分钟内失败率 > 50% |
| EtlTaskExecutionTooLong | warning | P95 执行时间 > 5分钟 |
| EtlDataQualityIssues | warning | 10分钟内质量问题 > 10个 |

#### 数据库告警
| 告警名称 | 严重程度 | 触发条件 |
|---------|---------|---------|
| HighDatabaseConnections | warning | 活跃连接数 > 80 |

#### 业务指标告警
| 告警名称 | 严重程度 | 触发条件 |
|---------|---------|---------|
| DataSourceUnavailable | warning | 数据源状态异常 |
| OrderVolumeDrop | warning | 订单量相比昨日下降 > 50% |

#### 资源使用告警
| 告警名称 | 严重程度 | 触发条件 |
|---------|---------|---------|
| PrometheusStorageFull | warning | 存储使用率 > 85% |

## 应用指标

### 指标定义 (app/core/metrics.py)

#### HTTP 请求指标
- `app_http_requests_total` - HTTP请求总数 (labels: method, path, status)
- `app_http_request_duration_seconds` - HTTP请求耗时 (labels: method, path)

#### ETL 任务指标
- `app_etl_runs_total` - ETL任务执行次数 (labels: job_name, status)
- `app_etl_run_duration_seconds` - ETL任务执行耗时 (labels: job_name)
- `app_etl_records_processed_total` - ETL处理记录数 (labels: job_name, operation)
- `app_etl_quality_issues_total` - ETL数据质量问题数 (labels: job_name, issue_type)

#### 数据库指标
- `app_db_connections` - 数据库连接数 (labels: state)

#### 应用信息
- `app_info` - 应用信息 (labels: app_name, version, environment)

#### 业务指标
- `app_active_users` - 活跃用户数量
- `app_total_orders` - 订单总数
- `app_total_sales_amount` - 总销售额
- `app_data_source_status` - 数据源状态 (labels: source_name)

## 访问方式

- **Prometheus UI**: http://localhost:9090
- **Grafana**: http://localhost:3001 (admin/admin123)
- **应用指标**: http://localhost:8000/metrics

## 部署方式

```bash
# 启动所有服务
docker-compose up -d

# 查看 Prometheus 状态
curl http://localhost:9090/api/v1/status/targets

# 查看告警状态
curl http://localhost:9090/api/v1/alerts
```

## 扩展建议

1. **部署 AlertManager**: 配置告警通知渠道（邮件、钉钉、企业微信等）
2. **部署 mysqld_exporter**: 采集 MySQL 详细指标
3. **部署 node_exporter**: 采集服务器系统指标
4. **配置 Grafana Dashboard**: 导入预定义的监控面板
