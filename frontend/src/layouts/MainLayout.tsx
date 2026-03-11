import {
  AreaChartOutlined,
  DatabaseOutlined,
  LogoutOutlined,
  MenuFoldOutlined,
  MenuUnfoldOutlined,
  SyncOutlined
} from "@ant-design/icons";
import { Avatar, Button, Layout, Menu, Space, Typography } from "antd";
import { useMemo, useState } from "react";
import { Outlet, useLocation, useNavigate } from "react-router-dom";

import { clearAuth, getUser } from "../utils/auth";

const { Header, Sider, Content } = Layout;

export default function MainLayout() {
  const [collapsed, setCollapsed] = useState(false);
  const location = useLocation();
  const navigate = useNavigate();
  const user = getUser();

  const selectedKey = useMemo(() => {
    if (location.pathname.startsWith("/data-source")) {
      return "data-source";
    }
    if (location.pathname.startsWith("/etl")) {
      return "etl";
    }
    return "dashboard";
  }, [location.pathname]);

  return (
    <Layout style={{ minHeight: "100vh" }}>
      <Sider trigger={null} collapsible collapsed={collapsed} className="app-sider">
        <div className="brand">电商数据中台可视化分析平台</div>
        <Menu
          theme="dark"
          mode="inline"
          selectedKeys={[selectedKey]}
          items={[
            {
              key: "dashboard",
              icon: <AreaChartOutlined />,
              label: "运营看板",
              onClick: () => navigate("/dashboard")
            },
            {
              key: "data-source",
              icon: <DatabaseOutlined />,
              label: "数据源管理",
              onClick: () => navigate("/data-source")
            },
            {
              key: "etl",
              icon: <SyncOutlined />,
              label: "采集与ETL",
              onClick: () => navigate("/etl")
            }
          ]}
        />
      </Sider>
      <Layout>
        <Header className="app-header">
          <Button
            type="text"
            icon={collapsed ? <MenuUnfoldOutlined /> : <MenuFoldOutlined />}
            onClick={() => setCollapsed(!collapsed)}
          />
          <Space>
            <Avatar style={{ backgroundColor: "#1768ac" }}>{user?.username?.slice(0, 1).toUpperCase()}</Avatar>
            <Typography.Text strong>{user?.username ?? "访客"}</Typography.Text>
            <Button
              icon={<LogoutOutlined />}
              onClick={() => {
                clearAuth();
                navigate("/login", { replace: true });
              }}
            >
              退出登录
            </Button>
          </Space>
        </Header>
        <Content className="app-content">
          <Outlet />
        </Content>
      </Layout>
    </Layout>
  );
}
