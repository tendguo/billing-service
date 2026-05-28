import { apiClient } from './client'
import type {
  ChatCompletionResponse,
  ChatMessage,
  RechargeOrder,
  UsageRecord,
  UsageStatistics,
  WalletResponse,
  WalletTransaction,
} from '../types/billing'

export const getWallet = async (userId: string) => {
  const { data } = await apiClient.get<WalletResponse>('/billing/wallet', { params: { user_id: userId } })
  return data
}

export const getWalletTransactions = async (userId: string) => {
  const { data } = await apiClient.get<WalletTransaction[]>('/billing/wallet/transactions', { params: { user_id: userId } })
  return data
}

export const getUsageRecords = async (userId: string) => {
  const { data } = await apiClient.get<UsageRecord[]>('/billing/usage/records', { params: { user_id: userId } })
  return data
}

export const getUsageStatistics = async (userId: string) => {
  const { data } = await apiClient.get<UsageStatistics>('/billing/usage/statistics', { params: { user_id: userId } })
  return data
}

export const getRechargeOrders = async (userId: string) => {
  const { data } = await apiClient.get<RechargeOrder[]>('/billing/recharge/orders', { params: { user_id: userId } })
  return data
}

export const createRechargeOrder = async (payload: { user_id: string; amount_cny: string }) => {
  const { data } = await apiClient.post<RechargeOrder>('/billing/recharge/orders', payload)
  return data
}

export const markRechargeOrderPaid = async (orderNo: string) => {
  const { data } = await apiClient.post<RechargeOrder>(`/billing/recharge/orders/${orderNo}/mock-paid`)
  return data
}

export const createChatCompletion = async (payload: {
  user_id: string
  request_id: string
  model_name?: string
  feature_code?: string
  messages: ChatMessage[]
}) => {
  const { data } = await apiClient.post<ChatCompletionResponse>('/chat/completions', payload)
  return data
}
