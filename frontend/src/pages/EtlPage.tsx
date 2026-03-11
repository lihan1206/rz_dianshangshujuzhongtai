import {
  Alert,
  Button,
  Card,
  Col,
  Descriptions,
  Divider,
  Flex,
  Row,
  Space,
  Table,
  Tag,
  Typography,
  message
} from "antd";
import dayjs from "dayjs";
import { useEffect, useState } from "react";

import { fetchDataSources } from "../api/dataSource";
import { fetchAlerts, fetchEtlJobs, fetchLatestQuality, fetchLayerOverview, runCollect, runEtl } from "../api/etl";
import type { AlertItem, DataSource, EtlJob, LayerOverview, QualityReport } from "../types";
import { platformLabel } from "../utils/format";

function statusColor(status: string): string {
  if (status === "success") {
    return "success";
  }
  if (status === "failed") {
    return "error";
  }
  return "processing";
}

export default function EtlPage() {
  const [loading, setLoading] = useState(true);
  const [running, setRunning] = useState(false);
  const [sources, setSources] = useState<DataSource[]>([]);
  const [jobs, setJobs] = useState<EtlJob[]>([]);
  const [overview, setOverview] = useState<LayerOverview | null>(null);
  const [quality, setQuality] = useState<QualityReport | null>(null);
  const [alerts, setAlerts] = useState<AlertItem[]>([]);

  const load = async () => {
    setLoading(true);
    try {
      const [sourceData, jobData, overviewData, qualityData, alertData] = await Promise.all([
        fetchDataSources(),
        fetchEtlJobs(),
        fetchLayerOverview(),
        fetchLatestQuality(),
        fetchAlerts()
      ]);
      setSources(sourceData);
      setJobs(jobData);
      setOverview(overviewData);
      setQuality(qualityData);
      setAlerts(alertData);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const runPipeline = async (mode: "full" | "incremental") => {
    setRunning(true);
    try {
      await runEtl(mode);
      message.success(mode === "full" ? "全量ETL已执行完成" : "增量ETL已执行完成");
      await load();
    } finally {
      setRunning(false);
    }
  };

  return (
    <Flex vertical gap={16}>
      <Card title="采集与ETL调度" variant="borderless" loading={loading}>
        <Flex wrap gap={12}>
          <Button type="primary" loading={running} onClick={() => runPipeline("full")}>
            执行全量ETL
          </Button>
          <Button loading={running} onClick={() => runPipeline("incremental")}>
            执行增量ETL
          </Button>
        </Flex>

        <Divider />

        <Typography.Title level={5}>数据采集任务</Typography.Title>
        <Space direction="vertical" size={10} style={{ width: "100%" }}>
          {sources.map((source) => (
            <Card key={source.id} size="small" variant="outlined">
              <Flex justify="space-between" align="center" wrap>
                <Space size={12}>
                  <Tag color={source.status === "active" ? "success" : "default"}>{source.status === "active" ? "运行中" : "已暂停"}</Tag>
                  <Typography.Text strong>{source.name}</Typography.Text>
                  <Typography.Text type="secondary">{platformLabel(source.platform)}</Typography.Text>
                </Space>
                <Button
                  type="primary"
                  ghost
                  disabled={source.status !== "active"}
                  onClick={async () => {
                    setRunning(true);
                    try {
                      await runCollect(source.id);
                      message.success(`采集任务「${source.name}」执行完成`);
                      await load();
                    } finally {
                      setRunning(false);
                    }
                  }}
                >
                  立即采集
                </Button>
              </Flex>
            </Card>
          ))}
        </Space>
      </Card>

      <Row gutter={[16, 16]}>
        <Col xs={24} lg={12}>
          <Card title="分层数据概览" variant="borderless" loading={loading}>
            {overview && (
              <Descriptions column={2} size="small">
                <Descriptions.Item label="ODS原始层">{overview.ods_count}</Descriptions.Item>
                <Descriptions.Item label="DWD明细层">{overview.dwd_count}</Descriptions.Item>
                <Descriptions.Item label="DWS汇总层">{overview.dws_count}</Descriptions.Item>
                <Descriptions.Item label="ADS应用层">{overview.ads_count}</Descriptions.Item>
                <Descriptions.Item label="运行中采集源">{overview.active_sources}</Descriptions.Item>
              </Descriptions>
            )}
          </Card>
        </Col>
        <Col xs={24} lg={12}>
          <Card title="最新质量检查" variant="borderless" loading={loading}>
            {quality && (
              <Space direction="vertical" size={10} style={{ width: "100%" }}>
                <Typography.Text>任务：{quality.job_name ?? "暂无"}</Typography.Text>
                <Typography.Text>
                  状态：
                  <Tag color={statusColor(quality.status ?? "unknown")}>{quality.status ?? "unknown"}</Tag>
                </Typography.Text>
                {Array.isArray(quality.quality_report?.warnings) && quality.quality_report.warnings.length > 0 ? (
                  quality.quality_report.warnings.map((item, index) => (
                    <Alert key={`${item}-${index}`} type="warning" showIcon message={String(item)} />
                  ))
                ) : (
                  <Alert type="success" showIcon message="未发现数据质量告警" />
                )}
              </Space>
            )}
          </Card>
        </Col>
      </Row>

      <Card title="告警中心（近24小时）" variant="borderless" loading={loading}>
        {alerts.length === 0 ? (
          <Alert type="success" showIcon message="当前暂无告警" />
        ) : (
          <Space direction="vertical" style={{ width: "100%" }}>
            {alerts.map((item, idx) => (
              <Alert
                key={`${item.job_name}-${idx}`}
                type={item.level === "critical" ? "error" : "warning"}
                showIcon
                message={`${item.job_name} - ${item.message}`}
                description={dayjs(item.time).format("YYYY-MM-DD HH:mm:ss")}
              />
            ))}
          </Space>
        )}
      </Card>

      <Card title="任务执行记录" variant="borderless" loading={loading}>
        <Table
          rowKey="id"
          dataSource={jobs}
          pagination={{ pageSize: 8, showSizeChanger: false }}
          columns={[
            { title: "任务名称", dataIndex: "job_name" },
            { title: "执行模式", dataIndex: "mode", width: 120 },
            {
              title: "状态",
              dataIndex: "status",
              width: 100,
              render: (value) => <Tag color={statusColor(value)}>{value}</Tag>
            },
            { title: "输入量", dataIndex: "total_input", width: 100 },
            { title: "输出量", dataIndex: "total_output", width: 100 },
            { title: "错误数", dataIndex: "error_count", width: 100 },
            {
              title: "开始时间",
              dataIndex: "started_at",
              width: 170,
              render: (value) => dayjs(value).format("YYYY-MM-DD HH:mm:ss")
            },
            {
              title: "完成时间",
              dataIndex: "finished_at",
              width: 170,
              render: (value) => (value ? dayjs(value).format("YYYY-MM-DD HH:mm:ss") : "-")
            }
          ]}
        />
      </Card>
    </Flex>
  );
}
