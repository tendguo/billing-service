import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { Button, Card, Form, Input, Table, Typography, message } from 'antd'

import { createPrice, getPrices } from '../../api/admin'

export function PricesPage() {
  const queryClient = useQueryClient()
  const [form] = Form.useForm<{
    model_name: string
    input_cost_per_1k_tokens: string
    output_cost_per_1k_tokens: string
    input_credit_per_1k_tokens: string
    output_credit_per_1k_tokens: string
  }>()
  const query = useQuery({ queryKey: ['billing-prices'], queryFn: getPrices })
  const mutation = useMutation({
    mutationFn: createPrice,
    onSuccess: () => {
      message.success('价格已更新')
      queryClient.invalidateQueries({ queryKey: ['billing-prices'] })
    },
  })

  return (
    <div>
      <Typography.Title level={3}>价格管理</Typography.Title>
      <Card style={{ marginBottom: 16 }}>
        <Form
          layout="vertical"
          form={form}
          initialValues={{
            model_name: 'deepseek-v4-pro',
            input_cost_per_1k_tokens: '0.002',
            output_cost_per_1k_tokens: '0.008',
            input_credit_per_1k_tokens: '0.01',
            output_credit_per_1k_tokens: '0.02',
          }}
          onFinish={(values) => mutation.mutate(values)}
        >
          <Form.Item name="model_name" label="模型名" rules={[{ required: true }]}>
            <Input />
          </Form.Item>
          <Form.Item name="input_cost_per_1k_tokens" label="Input 成本价 / 1K" rules={[{ required: true }]}>
            <Input />
          </Form.Item>
          <Form.Item name="output_cost_per_1k_tokens" label="Output 成本价 / 1K" rules={[{ required: true }]}>
            <Input />
          </Form.Item>
          <Form.Item name="input_credit_per_1k_tokens" label="Input 销售价 / 1K" rules={[{ required: true }]}>
            <Input />
          </Form.Item>
          <Form.Item name="output_credit_per_1k_tokens" label="Output 销售价 / 1K" rules={[{ required: true }]}>
            <Input />
          </Form.Item>
          <Button type="primary" htmlType="submit" loading={mutation.isPending}>
            保存价格
          </Button>
        </Form>
      </Card>
      <Table
        rowKey="model_name"
        loading={query.isLoading}
        dataSource={query.data ?? []}
        columns={[
          { title: '模型', dataIndex: 'model_name' },
          { title: 'Input 成本价', dataIndex: 'input_cost_per_1k_tokens' },
          { title: 'Output 成本价', dataIndex: 'output_cost_per_1k_tokens' },
          { title: 'Input 销售价', dataIndex: 'input_credit_per_1k_tokens' },
          { title: 'Output 销售价', dataIndex: 'output_credit_per_1k_tokens' },
          { title: '生效时间', dataIndex: 'effective_at' },
        ]}
      />
    </div>
  )
}
