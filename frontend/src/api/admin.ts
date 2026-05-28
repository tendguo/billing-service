import { apiClient } from './client'
import type { BillingModel, PriceResponse, ProfitStatistics } from '../types/billing'

export const getBillingModels = async () => {
  const { data } = await apiClient.get<BillingModel[]>('/admin/billing/models')
  return data
}

export const createBillingModel = async (payload: { provider: string; model_name: string; enabled: boolean }) => {
  const { data } = await apiClient.post<BillingModel>('/admin/billing/models', payload)
  return data
}

export const getPrices = async () => {
  const { data } = await apiClient.get<PriceResponse[]>('/admin/billing/prices')
  return data
}

export const createPrice = async (payload: {
  model_name: string
  input_cost_per_1k_tokens: string
  output_cost_per_1k_tokens: string
  input_credit_per_1k_tokens: string
  output_credit_per_1k_tokens: string
}) => {
  const { data } = await apiClient.post<PriceResponse[]>('/admin/billing/prices', payload)
  return data
}

export const getProfitStatistics = async () => {
  const { data } = await apiClient.get<ProfitStatistics>('/admin/billing/profit/statistics')
  return data
}
