# 电商数据中台可视化分析平台

## 🛠 技术栈
- Frontend: React 19 + TypeScript + Ant Design + ECharts + Vite
- Backend: FastAPI + SQLAlchemy + JWT + pandas + requests
- Database: MySQL 8.0（ODS / DWD / DWS / ADS 分层）
- Monitoring: Prometheus + Grafana

## 🚀 启动指南 (How to Run)
1. 确保 Docker Desktop 已启动。
2. 在根目录执行：`docker compose up --build`
3. 等待容器启动完成，首次启动会自动建表、填充演示数据并执行一次全量ETL。

## 🔗 服务地址 (Services)
- Frontend: http://localhost:3000
- Backend Swagger: http://localhost:8000/docs
- Database: localhost:3306 (user: root / pass: root)
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3001 (admin / admin123)

## 🧪 测试账号
- Admin: admin / 123456

## 📦 功能模块
- 数据采集：多数据源配置，支持“立即采集”，采集结果落地 ODS。
- ETL转换：支持全量/增量任务，DWD 明细建模，DWS/ADS 聚合输出。
- 数据质量：自动检查重复、缺失、非法金额、异常时间并输出告警。
- 可视化分析：运营看板、订单趋势、类目占比、平台分布、漏斗分析。
- 权限控制：RBAC（admin / ops / sales / analyst）。
- 监控告警：Prometheus 指标采集 + 告警规则；前端告警中心展示异常任务。

## ⏱ Airflow调度模板
- 已提供 DAG 模板：`backend/airflow/dags/ecommerce_etl_dag.py`
- 该模板按 `2` 小时间隔调用后端采集与ETL接口，可直接迁移到现有 Airflow 环境。
