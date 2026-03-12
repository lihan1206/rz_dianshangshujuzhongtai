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

// 表单校验规则
const formRules = {
  name: [
    { required: true, message: "请输入任务名称" },
    { min: 2, message: "任务名称至少2个字符" },
    { max: 120, message: "任务名称最多120个字符" },
    { pattern: /^\S.*\S$|^\S$/, message: "任务名称不能以空格开头或结尾" }
  ],
  platform: [
    { required: true, message: "请选择平台" }
  ],
  endpoint: [
    { required: true, message: "请输入接口地址" },
    { min: 5, message: "接口地址至少5个字符" },
    {
      pattern: /^(https?:\/\/.+|internal:\/\/[a-zA-Z_][a-zA-Z0-9_]*(?:\?.*)?)$/,
      message: "接口地址格式不正确，必须是有效的URL或以 internal:// 开头的内部地址"
    }
  ],
  schedule_cron: [
    { required: true, message: "请输入调度表达式" },
    { min: 3, message: "调度表达式至少3个字符" },
    {
      pattern: /^(@(yearly|monthly|weekly|daily|hourly|reboot)|(@every \d+[smhd])|((((\d+,)*\d+|(\d+\/\d+)|\*|\?)\s?){5,7}))$/,
      message: "调度表达式格式不正确，请使用标准 cron 格式或简写如 @hourly"
    }
  ],
  status: [
    { required: true, message: "请选择状态" }
  ],
  remark: [
    { max: 500, message: "备注最多500个字符" }
  ]
};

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

  const handleCreate = async () => {
    try {
      const values = await form.validateFields();
      setSaving(true);
      await createDataSource(values);
      message.success("数据源创建成功");
      setVisible(false);
      form.resetFields();
      await load();
    } catch (error: unknown) {
      if (error instanceof Error && error.message) {
        message.error(error.message);
      }
    } finally {
      setSaving(false);
    }
  };

  const handleCancel = () => {
    setVisible(false);
    form.resetFields();
  };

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
        onCancel={handleCancel}
        onOk={handleCreate}
        okText="创建"
        cancelText="取消"
        confirmLoading={saving}
        destroyOnClose
      >
        <Form
          form={form}
          layout="vertical"
          initialValues={{ status: "active" }}
          preserve={false}
        >
          <Form.Item
            name="name"
            label="任务名称"
            rules={formRules.name}
            validateTrigger={["onChange", "onBlur"]}
          >
            <Input placeholder="例如：淘宝订单同步任务" maxLength={120} showCount />
          </Form.Item>

          <Form.Item
            name="platform"
            label="平台"
            rules={formRules.platform}
          >
            <Select
              placeholder="请选择平台"
              options={[
                { label: "淘宝", value: "taobao" },
                { label: "京东", value: "jd" },
                { label: "拼多多", value: "pinduoduo" },
                { label: "自营", value: "self" }
              ]}
            />
          </Form.Item>

          <Form.Item
            name="endpoint"
            label="接口地址"
            rules={formRules.endpoint}
            validateTrigger={["onChange", "onBlur"]}
          >
            <Input placeholder="https://api.example.com/orders 或 internal://orders" maxLength={255} />
          </Form.Item>

          <Form.Item
            name="schedule_cron"
            label="调度表达式"
            rules={formRules.schedule_cron}
            validateTrigger={["onChange", "onBlur"]}
            extra={
              <Typography.Text type="secondary" style={{ fontSize: 12 }}>
                支持标准 cron 格式（如 &quot;0 */2 * * *&quot;）或简写（如 @hourly, @daily）
              </Typography.Text>
            }
          >
            <Input placeholder="0 */2 * * * 或 @hourly" maxLength={60} />
          </Form.Item>

          <Form.Item
            name="status"
            label="任务状态"
            rules={formRules.status}
          >
            <Select
              placeholder="请选择状态"
              options={[
                { label: "运行中", value: "active" },
                { label: "已暂停", value: "paused" }
              ]}
            />
          </Form.Item>

          <Form.Item
            name="remark"
            label="备注"
            rules={formRules.remark}
          >
            <Input.TextArea
              rows={3}
              placeholder="填写任务说明（可选）"
              maxLength={500}
              showCount
            />
          </Form.Item>
        </Form>
      </Modal>
    </Card>
  );
}
