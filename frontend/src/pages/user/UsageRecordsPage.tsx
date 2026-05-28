import { useQuery } from '@tanstack/react-query'
import { Table, Typography } from 'antd'

import { getUsageRecords } from '../../api/billing'

const userId = 'u_123'

export function UsageRecordsPage() {
  const query = useQuery({ queryKey: ['usage-records', userId], queryFn: () => getUsageRecords(userId) })

  return (
    <div>
      <Typography.Title level={3}>消耗记录</Typography.Title>
      <Table
        rowKey="request_id"
        loading={query.isLoading}
        dataSource={query.data ?? []}
        columns={[
          { title: '请求号', dataIndex: 'request_id' },
          { title: '功能', dataIndex: 'feature_code' },
          { title: '模型', dataIndex: 'model_name' },
          { title: '输入 Token', dataIndex: 'input_tokens' },
          { title: '输出 Token', dataIndex: 'output_tokens' },
          { title: '扣费算力', dataIndex: 'charged_credits' },
          { title: '模型成本', dataIndex: 'actual_cost_cny' },
          { title: '毛利', dataIndex: 'gross_profit_cny' },
          { title: '时间', dataIndex: 'created_at' },
        ]}
      />
    </div>
  )
}
