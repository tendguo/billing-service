import { createBrowserRouter, Navigate } from 'react-router-dom'

import { AppShell } from '../components/AppShell'
import { ModelsPage } from '../pages/admin/ModelsPage'
import { PricesPage } from '../pages/admin/PricesPage'
import { ProfitStatisticsPage } from '../pages/admin/ProfitStatisticsPage'
import { ChatDemoPage } from '../pages/user/ChatDemoPage'
import { RechargeOrdersPage } from '../pages/user/RechargeOrdersPage'
import { TransactionsPage } from '../pages/user/TransactionsPage'
import { UsageRecordsPage } from '../pages/user/UsageRecordsPage'
import { WalletPage } from '../pages/user/WalletPage'

export const router = createBrowserRouter([
  {
    path: '/',
    element: <AppShell />,
    children: [
      { index: true, element: <Navigate to="/user/wallet" replace /> },
      { path: '/user/wallet', element: <WalletPage /> },
      { path: '/user/chat-demo', element: <ChatDemoPage /> },
      { path: '/user/recharge-orders', element: <RechargeOrdersPage /> },
      { path: '/user/transactions', element: <TransactionsPage /> },
      { path: '/user/usage-records', element: <UsageRecordsPage /> },
      { path: '/admin/models', element: <ModelsPage /> },
      { path: '/admin/prices', element: <PricesPage /> },
      { path: '/admin/profit-statistics', element: <ProfitStatisticsPage /> },
    ],
  },
])
