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
import { z } from "zod";

import { createDataSource, deleteDataSource, fetchDataSources } from "../api/dataSource";
import type { DataSource, DataSourcePayload } from "../types";
import { platformLabel, statusLabel } from "../utils/format";

const cronRegex = /^(\*|([0-9]|[1-5][0-9])(-([0-9]|[1-5][0-9]))?(,([0-9]|[1-5][0-9])(-([0-9]|[1-5][0-9]))?)*|\*\/([0-9]|[1-5][0-9]))\s+(\*|([0-9]|1[0-9]|2[0-3])(-([0-9]|1[0-9]|2[0-3]))?(,([0-9]|1[0-9]|2[0-3])(-([0-9]|1[0-9]|2[0-3]))?)*|\*\/([0-9]|1[0-9]|2[0-3]))\s+(\*|([1-9]|[12][0-9]|3[01])(-([1-9]|[12][0-9]|3[01]))?(,([1-9]|[12][0-9]|3[01])(-([1-9]|[12][0-9]|3[01]))?)*|\*\/([1-9]|[12][0-9]|3[01]))\s+(\*|([1-9]|1[0-2])(-([1-9]|1[0-2]))?(,([1-9]|1[0-2])(-([1-9]|1[0-2]))?)*|\*\/([1-9]|1[0-2]))\s+(\*|([0-6])(-([0-6]))?(,([0-6])(-([0-6]))?)*|\*\/([0-6]))$/;

const dataSourceSchema = z.object({
  name: z.string().min(2, "任务名称至少2个字符").max(50, "任务名称不能超过50个字符"),
  platform: z.enum(["taobao", "jd", "pinduoduo", "self"], { errorMap: () => ({ message: "请选择有效的平台" }) }),
  endpoint: z.string().url("请输入有效的接口地址，例如：https://api.example.com/orders"),
  schedule_cron: z.string().regex(cronRegex, "请输入有效的Cron表达式，例如：0 */2 * * *"),
  status: z.enum(["active", "paused"], { errorMap: () => ({ message: "请选择有效的状态" }) }),
  remark: z.string().max(200, "备注不能超过200个字符").optional()
});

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
          try {
            const values = await form.validateFields();
            const parsed = dataSourceSchema.safeParse(values);
            if (!parsed.success) {
              const firstError = parsed.error.issues[0];
              message.warning(firstError?.message ?? "请检查表单内容");
              return;
            }
            setSaving(true);
            await createDataSource(parsed.data);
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
          <Form.Item 
            name="name" 
            label="任务名称" 
            rules={[
              { required: true, message: "请输入任务名称" },
              { min: 2, message: "任务名称至少2个字符" },
              { max: 50, message: "任务名称不能超过50个字符" }
            ]}
          >
            <Input placeholder="例如：淘宝订单同步任务" maxLength={50} showCount />
          </Form.Item>
          <Form.Item name="platform" label="平台" rules={[{ required: true, message: "请选择平台" }]}>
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
            rules={[
              { required: true, message: "请输入接口地址" },
              { type: "url", message: "请输入有效的接口地址，例如：https://api.example.com/orders" }
            ]}
          >
            <Input placeholder="https://api.example.com/orders" />
          </Form.Item>
          <Form.Item 
            name="schedule_cron" 
            label="调度表达式" 
            rules={[
              { required: true, message: "请输入调度表达式" },
              { pattern: cronRegex, message: "请输入有效的Cron表达式，例如：0 */2 * * *" }
            ]}
            extra="格式：分 时 日 月 周，例如：0 */2 * * * 表示每2小时执行一次"
          >
            <Input placeholder="0 */2 * * *" />
          </Form.Item>
          <Form.Item name="status" label="任务状态" rules={[{ required: true, message: "请选择状态" }]}>
            <Select 
              placeholder="请选择状态"
              options={[{ label: "运行中", value: "active" }, { label: "已暂停", value: "paused" }]} 
            />
          </Form.Item>
          <Form.Item 
            name="remark" 
            label="备注"
            rules={[{ max: 200, message: "备注不能超过200个字符" }]}
          >
            <Input.TextArea rows={3} placeholder="填写任务说明（可选）" maxLength={200} showCount />
          </Form.Item>
        </Form>
      </Modal>
    </Card>
  );
}
