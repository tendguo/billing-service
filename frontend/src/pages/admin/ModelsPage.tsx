import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { Button, Card, Form, Input, Switch, Table, Typography, message } from 'antd'

import { createBillingModel, getBillingModels } from '../../api/admin'

export function ModelsPage() {
  const queryClient = useQueryClient()
  const [form] = Form.useForm<{ provider: string; model_name: string; enabled: boolean }>()
  const query = useQuery({ queryKey: ['billing-models'], queryFn: getBillingModels })
  const mutation = useMutation({
    mutationFn: createBillingModel,
    onSuccess: () => {
      message.success('模型已创建')
      form.resetFields()
      queryClient.invalidateQueries({ queryKey: ['billing-models'] })
    },
  })

  return (
    <div>
      <Typography.Title level={3}>模型管理</Typography.Title>
      <Card style={{ marginBottom: 16 }}>
        <Form layout="inline" form={form} initialValues={{ provider: 'deepseek', enabled: true }} onFinish={(values) => mutation.mutate(values)}>
          <Form.Item name="provider" label="Provider" rules={[{ required: true }]}>
            <Input />
          </Form.Item>
          <Form.Item name="model_name" label="Model" rules={[{ required: true }]}>
            <Input />
          </Form.Item>
          <Form.Item name="enabled" label="启用" valuePropName="checked">
            <Switch />
          </Form.Item>
          <Form.Item>
            <Button type="primary" htmlType="submit" loading={mutation.isPending}>
              新增模型
            </Button>
          </Form.Item>
        </Form>
      </Card>
      <Table
        rowKey="id"
        loading={query.isLoading}
        dataSource={query.data ?? []}
        columns={[
          { title: 'Provider', dataIndex: 'provider' },
          { title: 'Model', dataIndex: 'model_name' },
          { title: 'Enabled', dataIndex: 'enabled', render: (value) => String(value) },
          { title: 'Created At', dataIndex: 'created_at' },
        ]}
      />
    </div>
  )
}
