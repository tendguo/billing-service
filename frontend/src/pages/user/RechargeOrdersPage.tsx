import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { Button, Card, Form, InputNumber, Space, Table, Typography, message } from 'antd'

import { createRechargeOrder, getRechargeOrders, getWallet, markRechargeOrderPaid } from '../../api/billing'

const userId = 'u_123'

export function RechargeOrdersPage() {
  const queryClient = useQueryClient()
  const [form] = Form.useForm<{ amount: number }>()
  const ordersQuery = useQuery({ queryKey: ['recharge-orders', userId], queryFn: () => getRechargeOrders(userId) })

  const createMutation = useMutation({
    mutationFn: (amount: number) => createRechargeOrder({ user_id: userId, amount_cny: String(amount) }),
    onSuccess: () => {
      message.success('充值订单已创建')
      form.resetFields()
      queryClient.invalidateQueries({ queryKey: ['recharge-orders', userId] })
    },
  })

  const paidMutation = useMutation({
    mutationFn: (orderNo: string) => markRechargeOrderPaid(orderNo),
    onSuccess: () => {
      message.success('订单已 mock 支付成功')
      queryClient.invalidateQueries({ queryKey: ['recharge-orders', userId] })
      queryClient.invalidateQueries({ queryKey: ['wallet', userId] })
    },
  })

  return (
    <div>
      <Typography.Title level={3}>充值记录</Typography.Title>
      <Card style={{ marginBottom: 16 }}>
        <Form
          layout="inline"
          form={form}
          onFinish={(values) => createMutation.mutate(values.amount)}
          initialValues={{ amount: 10 }}
        >
          <Form.Item name="amount" label="充值金额" rules={[{ required: true }]}>
            <InputNumber min={1} step={1} />
          </Form.Item>
          <Form.Item>
            <Space>
              <Button htmlType="submit" type="primary" loading={createMutation.isPending}>
                创建订单
              </Button>
              <Button onClick={() => form.setFieldsValue({ amount: 10 })}>10</Button>
              <Button onClick={() => form.setFieldsValue({ amount: 50 })}>50</Button>
              <Button onClick={() => form.setFieldsValue({ amount: 100 })}>100</Button>
            </Space>
          </Form.Item>
        </Form>
      </Card>
      <Table
        rowKey="order_no"
        loading={ordersQuery.isLoading}
        dataSource={ordersQuery.data ?? []}
        columns={[
          { title: '订单号', dataIndex: 'order_no' },
          { title: '金额(CNY)', dataIndex: 'amount_cny' },
          { title: '算力', dataIndex: 'credits' },
          { title: '状态', dataIndex: 'status' },
          { title: '创建时间', dataIndex: 'created_at' },
          {
            title: '操作',
            render: (_, record) => (
              <Button
                disabled={record.status === 'paid'}
                loading={paidMutation.isPending}
                onClick={() => paidMutation.mutate(record.order_no)}
              >
                mock-paid
              </Button>
            ),
          },
        ]}
      />
    </div>
  )
}
