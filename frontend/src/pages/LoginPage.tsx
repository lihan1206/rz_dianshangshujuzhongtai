import { LockOutlined, UserOutlined } from "@ant-design/icons";
import { Button, Card, Flex, Form, Input, Typography, message } from "antd";
import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { z } from "zod";

import { loginApi } from "../api/auth";
import { setAuth } from "../utils/auth";

const schema = z.object({
  username: z.string().min(2, "用户名至少2位"),
  password: z.string().min(6, "密码至少6位")
});

export default function LoginPage() {
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  return (
    <div className="login-page">
      <Card className="login-card" variant="borderless">
        <Flex vertical gap={4} style={{ marginBottom: 20 }}>
          <Typography.Title level={3} style={{ margin: 0 }}>
            电商数据中台可视化分析平台
          </Typography.Title>
          <Typography.Text type="secondary">请使用测试账号登录，查看实时分析看板</Typography.Text>
        </Flex>

        <Form
          layout="vertical"
          onFinish={async (values) => {
            const parsed = schema.safeParse(values);
            if (!parsed.success) {
              message.warning(parsed.error.issues[0]?.message ?? "请输入有效的登录信息");
              return;
            }

            try {
              setLoading(true);
              const result = await loginApi(parsed.data.username, parsed.data.password);
              setAuth(result.access_token, result.user);
              message.success("登录成功，欢迎回来");
              navigate("/dashboard", { replace: true });
            } finally {
              setLoading(false);
            }
          }}
        >
          <Form.Item label="用户名" name="username" rules={[{ required: true, message: "请输入用户名" }]}
          >
            <Input prefix={<UserOutlined />} placeholder="请输入用户名" />
          </Form.Item>
          <Form.Item label="密码" name="password" rules={[{ required: true, message: "请输入密码" }]}
          >
            <Input.Password prefix={<LockOutlined />} placeholder="请输入密码" />
          </Form.Item>
          <Button type="primary" htmlType="submit" block loading={loading}>
            登录系统
          </Button>
        </Form>

        <div className="test-account">
          <Typography.Text>测试账号：admin / 123456</Typography.Text>
        </div>
      </Card>
    </div>
  );
}
