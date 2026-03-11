import { Skeleton, Space } from "antd";

export default function PageLoading() {
  return (
    <Space direction="vertical" size={16} style={{ width: "100%" }}>
      <Skeleton.Node active style={{ width: "100%", height: 64 }} />
      <Skeleton active paragraph={{ rows: 8 }} />
    </Space>
  );
}
