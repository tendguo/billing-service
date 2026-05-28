import { Layout, Menu, Typography } from 'antd'
import { Link, Outlet, useLocation } from 'react-router-dom'

const { Header, Content, Sider } = Layout

const items = [
  { key: '/user/wallet', label: <Link to="/user/wallet">算力中心</Link> },
  { key: '/user/chat-demo', label: <Link to="/user/chat-demo">LLM 对话</Link> },
  { key: '/user/recharge-orders', label: <Link to="/user/recharge-orders">充值记录</Link> },
  { key: '/user/transactions', label: <Link to="/user/transactions">钱包流水</Link> },
  { key: '/user/usage-records', label: <Link to="/user/usage-records">消耗记录</Link> },
  { key: '/admin/models', label: <Link to="/admin/models">模型管理</Link> },
  { key: '/admin/prices', label: <Link to="/admin/prices">价格管理</Link> },
  { key: '/admin/profit-statistics', label: <Link to="/admin/profit-statistics">利润统计</Link> },
]

export function AppShell() {
  const location = useLocation()

  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Sider width={220} theme="light">
        <div style={{ padding: 16 }}>
          <Typography.Title level={4} style={{ margin: 0 }}>
            Billing Service
          </Typography.Title>
        </div>
        <Menu mode="inline" selectedKeys={[location.pathname]} items={items} />
      </Sider>
      <Layout>
        <Header style={{ background: '#fff', padding: '0 24px' }}>
          <Typography.Title level={4} style={{ margin: '16px 0' }}>
            算力充值与 Token 计费
          </Typography.Title>
        </Header>
        <Content style={{ padding: 24 }}>
          <Outlet />
        </Content>
      </Layout>
    </Layout>
  )
}
