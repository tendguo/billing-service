import { useQuery } from '@tanstack/react-query'
import { Table, Typography } from 'antd'

import { getWalletTransactions } from '../../api/billing'

const userId = 'u_123'

export function TransactionsPage() {
  const query = useQuery({ queryKey: ['wallet-transactions', userId], queryFn: () => getWalletTransactions(userId) })

  return (
    <div>
      <Typography.Title level={3}>钱包流水</Typography.Title>
      <Table
        rowKey="id"
        loading={query.isLoading}
        dataSource={query.data ?? []}
        columns={[
          { title: '类型', dataIndex: 'transaction_type' },
          { title: '变动值', dataIndex: 'amount' },
          { title: '变动前余额', dataIndex: 'balance_before' },
          { title: '变动后余额', dataIndex: 'balance_after' },
          { title: '请求号', dataIndex: 'request_id' },
          { title: '订单号', dataIndex: 'order_no' },
          { title: '备注', dataIndex: 'note' },
          { title: '时间', dataIndex: 'created_at' },
        ]}
      />
    </div>
  )
}
