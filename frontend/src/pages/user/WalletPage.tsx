import { useQuery } from '@tanstack/react-query'
import { Card, Col, Row, Statistic, Typography } from 'antd'

import { getUsageStatistics, getWallet } from '../../api/billing'

const userId = 'u_123'

export function WalletPage() {
  const walletQuery = useQuery({ queryKey: ['wallet', userId], queryFn: () => getWallet(userId) })
  const statsQuery = useQuery({ queryKey: ['usage-stats', userId], queryFn: () => getUsageStatistics(userId) })

  return (
    <div>
      <Typography.Title level={3}>算力中心</Typography.Title>
      <Row gutter={16}>
        <Col span={8}>
          <Card>
            <Statistic title="当前算力余额" value={walletQuery.data?.balance ?? '0.000000'} suffix="credits" />
          </Card>
        </Col>
        <Col span={8}>
          <Card>
            <Statistic title="累计消耗算力" value={statsQuery.data?.total_charged_credits ?? '0.000000'} suffix="credits" />
          </Card>
        </Col>
        <Col span={8}>
          <Card>
            <Statistic title="累计输入 Token" value={statsQuery.data?.total_input_tokens ?? 0} />
          </Card>
        </Col>
      </Row>
      <Card style={{ marginTop: 16 }}>
        <Typography.Paragraph>
          首期页面先聚焦功能可用性：余额、充值、流水、消耗记录都在左侧导航中可查看。
        </Typography.Paragraph>
      </Card>
    </div>
  )
}
