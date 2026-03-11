import { Card, Col, DatePicker, Flex, Row, Select, Skeleton, Table, Tag, Typography } from "antd";
import dayjs, { Dayjs } from "dayjs";
import EChartsReact from "echarts-for-react";
import { useEffect, useMemo, useState } from "react";

import {
  fetchCategoryDistribution,
  fetchFunnel,
  fetchOrders,
  fetchOverview,
  fetchPlatformDistribution,
  fetchTrend
} from "../api/dashboard";
import MetricCard from "../components/MetricCard";
import type { DistributionItem, FunnelData, OrderItem, Overview, TrendItem } from "../types";
import { formatCurrency, formatNumber, platformLabel, statusLabel } from "../utils/format";

const { RangePicker } = DatePicker;

interface FilterState {
  start_date?: string;
  end_date?: string;
  platform: string;
}

export default function DashboardPage() {
  const [filters, setFilters] = useState<FilterState>({
    start_date: dayjs().subtract(14, "day").format("YYYY-MM-DD"),
    end_date: dayjs().format("YYYY-MM-DD"),
    platform: "all"
  });
  const [loading, setLoading] = useState(true);
  const [overview, setOverview] = useState<Overview | null>(null);
  const [trend, setTrend] = useState<TrendItem[]>([]);
  const [category, setCategory] = useState<DistributionItem[]>([]);
  const [platform, setPlatform] = useState<DistributionItem[]>([]);
  const [funnel, setFunnel] = useState<FunnelData | null>(null);
  const [orders, setOrders] = useState<OrderItem[]>([]);

  useEffect(() => {
    async function load() {
      setLoading(true);
      try {
        const [overviewData, trendData, categoryData, platformData, funnelData, ordersData] = await Promise.all([
          fetchOverview(filters),
          fetchTrend(filters),
          fetchCategoryDistribution(filters),
          fetchPlatformDistribution(filters),
          fetchFunnel(filters),
          fetchOrders(filters)
        ]);
        setOverview(overviewData);
        setTrend(trendData);
        setCategory(categoryData);
        setPlatform(platformData);
        setFunnel(funnelData);
        setOrders(ordersData);
      } finally {
        setLoading(false);
      }
    }

    load();
  }, [filters]);

  const trendOption = useMemo(
    () => ({
      tooltip: { trigger: "axis" },
      legend: { data: ["销售额", "订单数"] },
      grid: { left: 40, right: 20, top: 48, bottom: 32 },
      xAxis: { type: "category", data: trend.map((item) => item.date) },
      yAxis: [
        { type: "value", name: "销售额" },
        { type: "value", name: "订单数" }
      ],
      series: [
        {
          name: "销售额",
          type: "line",
          smooth: true,
          data: trend.map((item) => item.sales),
          lineStyle: { width: 3 }
        },
        {
          name: "订单数",
          type: "bar",
          yAxisIndex: 1,
          data: trend.map((item) => item.orders),
          barWidth: 16
        }
      ]
    }),
    [trend]
  );

  const categoryOption = useMemo(
    () => ({
      tooltip: { trigger: "item" },
      series: [
        {
          type: "pie",
          radius: ["40%", "70%"],
          center: ["50%", "52%"],
          data: category,
          itemStyle: { borderRadius: 8, borderColor: "#fff", borderWidth: 2 }
        }
      ]
    }),
    [category]
  );

  const platformOption = useMemo(
    () => ({
      tooltip: { trigger: "axis" },
      xAxis: { type: "category", data: platform.map((item) => platformLabel(item.name)) },
      yAxis: { type: "value" },
      series: [
        {
          type: "bar",
          data: platform.map((item) => item.value),
          barWidth: 30,
          itemStyle: { borderRadius: [8, 8, 0, 0] }
        }
      ]
    }),
    [platform]
  );

  const funnelOption = useMemo(
    () => ({
      tooltip: { trigger: "item" },
      xAxis: { type: "value" },
      yAxis: {
        type: "category",
        data: ["浏览", "加购", "提交订单", "支付完成"]
      },
      series: [
        {
          type: "bar",
          data: funnel ? [funnel.browse, funnel.add_to_cart, funnel.order_submit, funnel.paid] : [],
          itemStyle: { borderRadius: 6 }
        }
      ],
      grid: { left: 88, right: 20, top: 20, bottom: 24 }
    }),
    [funnel]
  );

  const rangeValue = useMemo<[Dayjs, Dayjs] | null>(() => {
    if (!filters.start_date || !filters.end_date) {
      return null;
    }
    return [dayjs(filters.start_date), dayjs(filters.end_date)];
  }, [filters]);

  return (
    <Flex vertical gap={16}>
      <Card className="filter-card" variant="borderless">
        <Flex wrap gap={12} align="center" justify="space-between">
          <Typography.Title level={4} style={{ margin: 0 }}>
            经营数据总览
          </Typography.Title>
          <Flex gap={12} wrap>
            <RangePicker
              value={rangeValue}
              onChange={(dates) => {
                setFilters((prev) => ({
                  ...prev,
                  start_date: dates?.[0]?.format("YYYY-MM-DD"),
                  end_date: dates?.[1]?.format("YYYY-MM-DD")
                }));
              }}
            />
            <Select
              style={{ width: 160 }}
              value={filters.platform}
              options={[
                { label: "全部平台", value: "all" },
                { label: "淘宝", value: "taobao" },
                { label: "京东", value: "jd" },
                { label: "拼多多", value: "pinduoduo" },
                { label: "自营", value: "self" }
              ]}
              onChange={(value) => setFilters((prev) => ({ ...prev, platform: value }))}
            />
          </Flex>
        </Flex>
      </Card>

      {loading || !overview || !funnel ? (
        <Skeleton active paragraph={{ rows: 12 }} />
      ) : (
        <>
          <Row gutter={[16, 16]}>
            <Col xs={24} sm={12} lg={6}>
              <MetricCard title="总销售额" value={formatCurrency(overview.total_sales)} hint="统计周期内累计销售金额" />
            </Col>
            <Col xs={24} sm={12} lg={6}>
              <MetricCard title="总订单量" value={formatNumber(overview.total_orders)} hint="已支付与完成订单总数" />
            </Col>
            <Col xs={24} sm={12} lg={6}>
              <MetricCard title="平均客单价" value={formatCurrency(overview.avg_order_amount)} hint="总销售额 / 订单量" />
            </Col>
            <Col xs={24} sm={12} lg={6}>
              <MetricCard title="活跃用户数" value={formatNumber(overview.unique_users)} hint="去重后的下单用户数" />
            </Col>
          </Row>

          <Row gutter={[16, 16]}>
            <Col xs={24} lg={14}>
              <Card title="销售趋势" variant="borderless" className="chart-card">
                <EChartsReact option={trendOption} style={{ height: 320 }} />
              </Card>
            </Col>
            <Col xs={24} lg={10}>
              <Card title="类目销售占比" variant="borderless" className="chart-card">
                <EChartsReact option={categoryOption} style={{ height: 320 }} />
              </Card>
            </Col>
            <Col xs={24} lg={12}>
              <Card title="平台销售分布" variant="borderless" className="chart-card">
                <EChartsReact option={platformOption} style={{ height: 280 }} />
              </Card>
            </Col>
            <Col xs={24} lg={12}>
              <Card title="转化漏斗" variant="borderless" className="chart-card">
                <EChartsReact option={funnelOption} style={{ height: 280 }} />
              </Card>
            </Col>
          </Row>

          <Card title="最新订单明细" variant="borderless" className="chart-card">
            <Table
              rowKey="order_no"
              pagination={{ pageSize: 8, showSizeChanger: false }}
              dataSource={orders}
              columns={[
                { title: "订单号", dataIndex: "order_no", width: 170 },
                { title: "平台", dataIndex: "platform", render: (value) => platformLabel(value) },
                { title: "商品", dataIndex: "product_name" },
                { title: "类目", dataIndex: "category_name" },
                { title: "金额", dataIndex: "amount", render: (value) => formatCurrency(value) },
                {
                  title: "状态",
                  dataIndex: "status",
                  render: (value) => (
                    <Tag color={value === "delivered" ? "success" : value === "shipped" ? "processing" : "gold"}>
                      {statusLabel(value)}
                    </Tag>
                  )
                },
                {
                  title: "下单时间",
                  dataIndex: "created_at",
                  render: (value) => dayjs(value).format("YYYY-MM-DD HH:mm")
                }
              ]}
            />
          </Card>
        </>
      )}
    </Flex>
  );
}
