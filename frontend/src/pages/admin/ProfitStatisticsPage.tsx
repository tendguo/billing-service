import { useQuery } from '@tanstack/react-query'
import { Card, Col, Row, Statistic, Typography } from 'antd'

import { getProfitStatistics } from '../../api/admin'

export function ProfitStatisticsPage() {
  const query = useQuery({ queryKey: ['profit-statistics'], queryFn: getProfitStatistics })
  const data = query.data

  return (
    <div>
      <Typography.Title level={3}>利润统计</Typography.Title>
      <Row gutter={16}>
        <Col span={6}>
          <Card>
            <Statistic title="总充值金额" value={data?.total_recharge_amount_cny ?? '0.000000'} suffix="CNY" />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic title="总消耗算力" value={data?.total_consumed_credits ?? '0.000000'} suffix="credits" />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic title="实际模型成本" value={data?.total_actual_cost_cny ?? '0.000000'} suffix="CNY" />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic title="毛利" value={data?.total_gross_profit_cny ?? '0.000000'} suffix="CNY" />
          </Card>
        </Col>
      </Row>
    </div>
  )
}
