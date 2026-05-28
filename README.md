# Billing Service

一个可独立接入业务系统的算力充值与 Token 计费服务。

当前实现基于：

- 后端：FastAPI
- 前端：React + Vite + TypeScript
- 数据库：PostgreSQL
- 本地数据库运行方式：Docker Compose
- 首期内置模型：`deepseek-v4-pro`

核心目标：

- 售卖用户侧 `credits`（当前固定 `1 CNY = 1 credit`）
- 按模型 `input/output token` 分开计费
- 区分平台真实模型成本价与用户销售价
- 支持充值、预检、结算、退款、钱包流水、用量统计、利润统计
- 保证 `settle` / `refund` 幂等

---

## 1. 当前能力

### 用户侧能力

- 查看钱包余额
- 创建充值订单
- mock 支付成功并入账
- 预检余额是否足够
- 按真实 token usage 扣费
- 查看钱包流水
- 查看 usage 明细
- 查看 usage 汇总统计

### 管理侧能力

- 查看模型列表
- 新增模型
- 查看当前生效价格
- 新增一版模型价格
- 查看总充值、总消耗、总成本、总毛利

### 计费规则

成本价与销售价分离：

- `model_cost_prices`：平台调用模型的真实成本价
- `model_sale_prices`：用户侧 credits 销售价

计算公式：

```text
actual_cost_cny =
  input_tokens / 1000 * input_cost_per_1k_tokens
  + output_tokens / 1000 * output_cost_per_1k_tokens

charged_credits =
  input_tokens / 1000 * input_credit_per_1k_tokens
  + output_tokens / 1000 * output_credit_per_1k_tokens

gross_profit_cny =
  charged_credits - actual_cost_cny
```

默认全部使用 `Decimal + PostgreSQL NUMERIC(18, 6)`，不使用 float。

---

## 2. 已确认的 MVP 边界

当前版本按以下产品边界实现：

- 首期鉴权：**信任 `user_id`**，暂不接 JWT / session
- 价格生效规则：`settle` **按当前 active 价格**计费
- 退款能力：**仅支持全额退款**
- 前端范围：**功能型页面优先**，先打通流程

---

## 3. 技术架构

### Backend

- FastAPI
- SQLAlchemy 2.0
- Alembic
- psycopg 3
- Pydantic Settings
- `requirements.txt` + `venv` 本地运行

### Frontend

- React 18
- Vite
- TypeScript
- React Router
- TanStack Query
- Ant Design

### Database

- PostgreSQL 16
- 通过 `docker-compose.yml` 本地启动

---

## 4. 项目结构

```text
billing-service/
├── backend/
│   ├── app/
│   │   ├── core/
│   │   ├── models/
│   │   ├── routers/
│   │   ├── schemas/
│   │   ├── seed/
│   │   └── services/
│   ├── migrations/
│   ├── tests/
│   ├── alembic.ini
│   ├── pyproject.toml
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── api/
│   │   ├── app/
│   │   ├── components/
│   │   ├── pages/
│   │   └── types/
│   ├── package.json
│   └── .env.example
└── docker-compose.yml
```

---

## 5. 数据模型

当前核心表：

- `users`
- `credit_wallets`
- `wallet_transactions`
- `billing_models`
- `model_cost_prices`
- `model_sale_prices`
- `usage_records`
- `recharge_orders`
- `refund_records`

说明：

- `credit_wallets`：记录用户当前 credits 余额
- `wallet_transactions`：记录充值、扣费、退款流水
- `usage_records`：记录一次 settle 的 token、价格快照、成本、扣费、毛利
- `recharge_orders`：记录充值订单，当前支持 `pending` / `paid`
- `refund_records`：记录全额退款单

---

## 6. 幂等与一致性设计

### settle 幂等

- `usage_records.request_id` 唯一
- 重复调用同一个 `request_id` 的 `settle`，直接返回首次结算结果
- 若该 `request_id` 已被其它交易类型占用，则明确返回冲突错误

### refund 幂等

- `refund_records.request_id` 唯一
- 重复调用同一个 `request_id` 的 `refund`，直接返回首次退款结果
- 同一个原始 settle 只允许退款一次

### 钱包一致性

- 钱包余额变更、流水写入、usage/refund 记录写入都放在同一数据库事务里
- 钱包扣减时锁定钱包行，避免并发把余额扣成负数

---

## 7. 默认种子数据

执行 seed 后会自动初始化：

- `provider = deepseek`
- `model_name = deepseek-v4-pro`
- `enabled = true`

默认价格来自 `backend/.env.example`：

```env
DEFAULT_COST_INPUT_PER_1K_TOKENS=0.002000
DEFAULT_COST_OUTPUT_PER_1K_TOKENS=0.008000
DEFAULT_SALE_INPUT_PER_1K_TOKENS=0.010000
DEFAULT_SALE_OUTPUT_PER_1K_TOKENS=0.020000
```

---

## 8. 本地启动

### 8.1 环境要求

建议准备：

- Python 3.11+
- Node.js 18+
- npm
- Docker / Docker Compose

### 8.2 启动 PostgreSQL

在项目根目录执行：

```bash
docker compose up -d
```

默认数据库配置：

- host: `localhost`
- port: `54321`
- db: `billing_service`
- user: `billing`
- password: `billing`

### 8.3 启动 Backend

推荐使用 Python 虚拟环境。

1. 进入 backend 目录：

```bash
cd backend
```

2. 创建虚拟环境：

```bash
python3 -m venv .venv
```

3. 激活虚拟环境：

macOS / Linux:

```bash
source .venv/bin/activate
```

4. 安装依赖：

```bash
pip install -r requirements.txt
```

5. 复制环境变量：

```bash
cp .env.example .env
```

6. 执行 migration：

```bash
alembic -c alembic.ini upgrade head
```

7. 初始化默认模型和价格：

```bash
python app/seed/seed_initial_data.py
```

8. 使用 uvicorn 启动服务：

```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

或者直接使用启动脚本：

```bash
./start.sh
```

Backend 地址：

- API: `http://127.0.0.1:8007`
- Docs: `http://127.0.0.1:8007/docs`
- Health: `http://127.0.0.1:8007/health`

如果你在项目根目录操作，也可以直接这样启动：

```bash
cd backend
./start.sh
```

### 8.4 启动 Frontend

1. 安装依赖：

```bash
npm install --prefix frontend
```

2. 复制环境变量：

```bash
cp frontend/.env.example frontend/.env
```

3. 启动前端：

```bash
npm run dev --prefix frontend -- --host 127.0.0.1 --port 5174
```

Frontend 地址：

- `http://127.0.0.1:5174`

---

## 9. 测试与构建

### Backend tests

推荐在虚拟环境中执行：

```bash
cd backend
source .venv/bin/activate
pytest tests
```

当前已覆盖：

- 充值入账
- precheck 估算
- settle 幂等
- refund 幂等
- 退款用户归属校验
- 管理端利润统计

### Frontend build

```bash
npm run build --prefix frontend
```

---

## 10. API 概览

### 用户侧 API

- `POST /billing/precheck`
- `POST /billing/settle`
- `POST /billing/refund`
- `GET /billing/wallet`
- `GET /billing/wallet/transactions`
- `GET /billing/usage/records`
- `GET /billing/usage/statistics`
- `POST /billing/recharge/orders`
- `POST /billing/recharge/orders/{order_no}/mock-paid`
- `GET /billing/recharge/orders`

### 管理侧 API

- `GET /admin/billing/models`
- `POST /admin/billing/models`
- `GET /admin/billing/prices`
- `POST /admin/billing/prices`
- `GET /admin/billing/profit/statistics`

---

## 11. 典型调用流程

### 11.1 充值

创建订单：

```bash
curl -X POST http://127.0.0.1:8007/billing/recharge/orders \
  -H 'Content-Type: application/json' \
  -d '{
    "user_id": "u_123",
    "amount_cny": "10"
  }'
```

mock 支付成功：

```bash
curl -X POST http://127.0.0.1:8007/billing/recharge/orders/<order_no>/mock-paid
```

### 11.2 预检

```bash
curl -X POST http://127.0.0.1:8007/billing/precheck \
  -H 'Content-Type: application/json' \
  -d '{
    "user_id": "u_123",
    "feature_code": "ai_report",
    "model_name": "deepseek-v4-pro",
    "estimated_input_tokens": 3000,
    "estimated_output_tokens": 1500
  }'
```

### 11.3 结算

```bash
curl -X POST http://127.0.0.1:8007/billing/settle \
  -H 'Content-Type: application/json' \
  -d '{
    "user_id": "u_123",
    "request_id": "req_abc",
    "feature_code": "ai_report",
    "provider": "deepseek",
    "model_name": "deepseek-v4-pro",
    "input_tokens": 3000,
    "output_tokens": 1500,
    "provider_raw_usage": {}
  }'
```

### 11.4 退款

```bash
curl -X POST http://127.0.0.1:8007/billing/refund \
  -H 'Content-Type: application/json' \
  -d '{
    "user_id": "u_123",
    "request_id": "refund_001",
    "original_request_id": "req_abc",
    "reason": "provider failed downstream"
  }'
```

---

## 12. 前端页面说明

### 用户侧页面

- `/user/wallet`：算力余额与汇总概览
- `/user/recharge-orders`：充值订单、创建订单、mock-paid
- `/user/transactions`：钱包流水
- `/user/usage-records`：消耗记录

### 管理侧页面

- `/admin/models`：模型管理
- `/admin/prices`：价格管理
- `/admin/profit-statistics`：利润统计

注意：

- 当前前端页面中的演示用户默认写死为 `u_123`
- 这是当前 MVP 的简化处理，后续建议改成可切换用户或接真实登录态

---

## 13. 当前限制

当前版本是可运行的 MVP，还没有覆盖以下内容：

- 未接真实鉴权，当前直接信任 `user_id`
- 未接真实支付网关，仅支持 mock/manual paid
- 退款仅支持全额退款
- `settle` 按当前 active 价格计费，不做历史价格回溯
- 管理端利润统计当前是总量统计，未做按日期 / 模型 / 功能码筛选
- 前端为功能型页面，暂未做复杂图表与更细致交互
- 当前未实现多租户字段与权限隔离

---