import { ExclamationCircleFilled, PlusOutlined } from "@ant-design/icons";
import {
  Alert,
  Button,
  Card,
  Form,
  Input,
  Modal,
  Select,
  Space,
  Table,
  Tag,
  Typography,
  message
} from "antd";
import dayjs from "dayjs";
import { useEffect, useState } from "react";

import { createDataSource, deleteDataSource, fetchDataSources } from "../api/dataSource";
import type { DataSource, DataSourcePayload } from "../types";
import { platformLabel, statusLabel } from "../utils/format";

export default function DataSourcePage() {
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [visible, setVisible] = useState(false);
  const [items, setItems] = useState<DataSource[]>([]);
  const [form] = Form.useForm<DataSourcePayload>();

  const load = async () => {
    setLoading(true);
    try {
      const list = await fetchDataSources();
      setItems(list);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  return (
    <Card
      title="数据源任务管理"
      variant="borderless"
      extra={
        <Button type="primary" icon={<PlusOutlined />} onClick={() => setVisible(true)}>
          新建数据源
        </Button>
      }
    >
      <Table
        rowKey="id"
        loading={loading}
        dataSource={items}
        pagination={{ pageSize: 8, showSizeChanger: false }}
        columns={[
          { title: "任务名称", dataIndex: "name", width: 220 },
          { title: "平台", dataIndex: "platform", render: (value) => platformLabel(value) },
          { title: "接口地址", dataIndex: "endpoint", ellipsis: true },
          { title: "调度周期", dataIndex: "schedule_cron", width: 140 },
          {
            title: "状态",
            dataIndex: "status",
            width: 110,
            render: (value) => <Tag color={value === "active" ? "success" : "default"}>{statusLabel(value)}</Tag>
          },
          {
            title: "创建时间",
            dataIndex: "created_at",
            width: 180,
            render: (value) => dayjs(value).format("YYYY-MM-DD HH:mm")
          },
          {
            title: "操作",
            width: 120,
            render: (_, record) => (
              <Button
                danger
                type="link"
                onClick={() => {
                  Modal.confirm({
                    title: `确认删除「${record.name}」？`,
                    icon: <ExclamationCircleFilled style={{ color: "#d4380d" }} />,
                    okText: "确认删除",
                    okType: "danger",
                    cancelText: "取消",
                    content: (
                      <Space direction="vertical" size={12} style={{ marginTop: 8 }}>
                        <Typography.Text>
                          删除后将立即停止该采集任务，且无法恢复历史配置。
                        </Typography.Text>
                        <Alert
                          type="warning"
                          showIcon
                          message="风险提示"
                          description="建议先暂停任务并导出配置，再执行删除。"
                        />
                      </Space>
                    ),
                    onOk: async () => {
                      await deleteDataSource(record.id);
                      message.success("数据源已删除");
                      await load();
                    }
                  });
                }}
              >
                删除
              </Button>
            )
          }
        ]}
      />

      <Modal
        title="新建数据源任务"
        open={visible}
        onCancel={() => {
          setVisible(false);
          form.resetFields();
        }}
        onOk={async () => {
          const values = await form.validateFields();
          try {
            setSaving(true);
            await createDataSource(values);
            message.success("数据源创建成功");
            setVisible(false);
            form.resetFields();
            await load();
          } finally {
            setSaving(false);
          }
        }}
        okText="创建"
        cancelText="取消"
        confirmLoading={saving}
      >
        <Form form={form} layout="vertical" initialValues={{ status: "active" }}>
          <Form.Item name="name" label="任务名称" rules={[{ required: true, message: "请输入任务名称" }]}>
            <Input placeholder="例如：淘宝订单同步任务" />
          </Form.Item>
          <Form.Item name="platform" label="平台" rules={[{ required: true, message: "请选择平台" }]}>
            <Select
              options={[
                { label: "淘宝", value: "taobao" },
                { label: "京东", value: "jd" },
                { label: "拼多多", value: "pinduoduo" },
                { label: "自营", value: "self" }
              ]}
            />
          </Form.Item>
          <Form.Item name="endpoint" label="接口地址" rules={[{ required: true, message: "请输入接口地址" }]}>
            <Input placeholder="https://api.example.com/orders" />
          </Form.Item>
          <Form.Item name="schedule_cron" label="调度表达式" rules={[{ required: true, message: "请输入调度表达式" }]}>
            <Input placeholder="0 */2 * * *" />
          </Form.Item>
          <Form.Item name="status" label="任务状态" rules={[{ required: true, message: "请选择状态" }]}>
            <Select options={[{ label: "运行中", value: "active" }, { label: "已暂停", value: "paused" }]} />
          </Form.Item>
          <Form.Item name="remark" label="备注">
            <Input.TextArea rows={3} placeholder="填写任务说明（可选）" />
          </Form.Item>
        </Form>
      </Modal>
    </Card>
  );
}
