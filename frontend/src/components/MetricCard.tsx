import { Card, Typography } from "antd";

interface MetricCardProps {
  title: string;
  value: string;
  hint: string;
}

export default function MetricCard({ title, value, hint }: MetricCardProps) {
  return (
    <Card className="metric-card" variant="borderless">
      <Typography.Text type="secondary">{title}</Typography.Text>
      <Typography.Title level={3} style={{ margin: "8px 0 4px" }}>
        {value}
      </Typography.Title>
      <Typography.Text type="secondary">{hint}</Typography.Text>
    </Card>
  );
}
