export type WalletResponse = {
  user_id: string
  balance: string
}

export type WalletTransaction = {
  id: number
  user_id: string
  request_id: string | null
  transaction_type: string
  amount: string
  balance_before: string
  balance_after: string
  order_no: string | null
  note: string | null
  created_at: string
  updated_at: string
}

export type UsageRecord = {
  request_id: string
  user_id: string
  feature_code: string
  provider: string
  model_name: string
  input_tokens: number
  output_tokens: number
  actual_cost_cny: string
  charged_credits: string
  gross_profit_cny: string
  created_at: string
  updated_at: string
}

export type UsageStatistics = {
  user_id: string
  total_input_tokens: number
  total_output_tokens: number
  total_actual_cost_cny: string
  total_charged_credits: string
  total_gross_profit_cny: string
}

export type RechargeOrder = {
  order_no: string
  user_id: string
  amount_cny: string
  credits: string
  status: string
  created_at: string
  updated_at: string
}

export type BillingModel = {
  id: number
  provider: string
  model_name: string
  enabled: boolean
  created_at: string
  updated_at: string
}

export type PriceResponse = {
  model_name: string
  input_cost_per_1k_tokens: string
  output_cost_per_1k_tokens: string
  input_credit_per_1k_tokens: string
  output_credit_per_1k_tokens: string
  effective_at: string
}

export type ProfitStatistics = {
  total_recharge_amount_cny: string
  total_consumed_credits: string
  total_actual_cost_cny: string
  total_gross_profit_cny: string
}

export type ChatMessage = {
  role: 'system' | 'user' | 'assistant'
  content: string
}

export type ChatCompletionResponse = {
  request_id: string
  assistant_message: string
  input_tokens: number
  output_tokens: number
  charged_credits: string
  actual_cost_cny: string
  gross_profit_cny: string
  wallet_balance_after: string
  provider_raw_usage: Record<string, unknown> | null
}
