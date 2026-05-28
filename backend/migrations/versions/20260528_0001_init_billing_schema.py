"""init billing schema

Revision ID: 20260528_0001
Revises:
Create Date: 2026-05-28 00:00:00
"""

from alembic import op
import sqlalchemy as sa


revision = "20260528_0001"
down_revision = None
branch_labels = None
depends_on = None


numeric = sa.Numeric(18, 6)


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_table(
        "billing_models",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("provider", sa.String(length=64), nullable=False),
        sa.Column("model_name", sa.String(length=128), nullable=False),
        sa.Column("enabled", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_billing_models_model_name", "billing_models", ["model_name"], unique=True)
    op.create_table(
        "credit_wallets",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("user_id", sa.String(length=64), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("balance", numeric, nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_credit_wallets_user_id", "credit_wallets", ["user_id"], unique=True)
    op.create_table(
        "wallet_transactions",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("user_id", sa.String(length=64), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("wallet_id", sa.Integer(), sa.ForeignKey("credit_wallets.id"), nullable=False),
        sa.Column("request_id", sa.String(length=128), nullable=True),
        sa.Column("transaction_type", sa.String(length=32), nullable=False),
        sa.Column("amount", numeric, nullable=False),
        sa.Column("balance_before", numeric, nullable=False),
        sa.Column("balance_after", numeric, nullable=False),
        sa.Column("order_no", sa.String(length=128), nullable=True),
        sa.Column("note", sa.String(length=255), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_wallet_transactions_user_id", "wallet_transactions", ["user_id"], unique=False)
    op.create_index("uq_wallet_transactions_request_id", "wallet_transactions", ["request_id"], unique=True)
    op.create_index("uq_wallet_transactions_order_no", "wallet_transactions", ["order_no"], unique=True)
    op.create_table(
        "model_cost_prices",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("billing_model_id", sa.Integer(), sa.ForeignKey("billing_models.id"), nullable=False),
        sa.Column("input_cost_per_1k_tokens", numeric, nullable=False),
        sa.Column("output_cost_per_1k_tokens", numeric, nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("effective_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_model_cost_prices_billing_model_id", "model_cost_prices", ["billing_model_id"], unique=False)
    op.create_table(
        "model_sale_prices",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("billing_model_id", sa.Integer(), sa.ForeignKey("billing_models.id"), nullable=False),
        sa.Column("input_credit_per_1k_tokens", numeric, nullable=False),
        sa.Column("output_credit_per_1k_tokens", numeric, nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("effective_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_model_sale_prices_billing_model_id", "model_sale_prices", ["billing_model_id"], unique=False)
    op.create_table(
        "usage_records",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("request_id", sa.String(length=128), nullable=False),
        sa.Column("user_id", sa.String(length=64), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("feature_code", sa.String(length=64), nullable=False),
        sa.Column("provider", sa.String(length=64), nullable=False),
        sa.Column("model_name", sa.String(length=128), nullable=False),
        sa.Column("input_tokens", sa.Integer(), nullable=False),
        sa.Column("output_tokens", sa.Integer(), nullable=False),
        sa.Column("input_cost_per_1k_tokens", numeric, nullable=False),
        sa.Column("output_cost_per_1k_tokens", numeric, nullable=False),
        sa.Column("input_credit_per_1k_tokens", numeric, nullable=False),
        sa.Column("output_credit_per_1k_tokens", numeric, nullable=False),
        sa.Column("actual_cost_cny", numeric, nullable=False),
        sa.Column("charged_credits", numeric, nullable=False),
        sa.Column("gross_profit_cny", numeric, nullable=False),
        sa.Column("provider_raw_usage", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_usage_records_request_id", "usage_records", ["request_id"], unique=True)
    op.create_index("ix_usage_records_user_id", "usage_records", ["user_id"], unique=False)
    op.create_index("ix_usage_records_feature_code", "usage_records", ["feature_code"], unique=False)
    op.create_index("ix_usage_records_model_name", "usage_records", ["model_name"], unique=False)
    op.create_table(
        "recharge_orders",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("order_no", sa.String(length=128), nullable=False),
        sa.Column("user_id", sa.String(length=64), nullable=False),
        sa.Column("amount_cny", numeric, nullable=False),
        sa.Column("credits", numeric, nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_recharge_orders_order_no", "recharge_orders", ["order_no"], unique=True)
    op.create_index("ix_recharge_orders_user_id", "recharge_orders", ["user_id"], unique=False)
    op.create_index("ix_recharge_orders_status", "recharge_orders", ["status"], unique=False)
    op.create_table(
        "refund_records",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("request_id", sa.String(length=128), nullable=False),
        sa.Column("original_request_id", sa.String(length=128), sa.ForeignKey("usage_records.request_id"), nullable=False),
        sa.Column("user_id", sa.String(length=64), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("refunded_credits", numeric, nullable=False),
        sa.Column("reason", sa.String(length=255), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_refund_records_request_id", "refund_records", ["request_id"], unique=True)
    op.create_index("ix_refund_records_original_request_id", "refund_records", ["original_request_id"], unique=False)
    op.create_index("ix_refund_records_user_id", "refund_records", ["user_id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_refund_records_user_id", table_name="refund_records")
    op.drop_index("ix_refund_records_original_request_id", table_name="refund_records")
    op.drop_index("ix_refund_records_request_id", table_name="refund_records")
    op.drop_table("refund_records")
    op.drop_index("ix_recharge_orders_status", table_name="recharge_orders")
    op.drop_index("ix_recharge_orders_user_id", table_name="recharge_orders")
    op.drop_index("ix_recharge_orders_order_no", table_name="recharge_orders")
    op.drop_table("recharge_orders")
    op.drop_index("ix_usage_records_model_name", table_name="usage_records")
    op.drop_index("ix_usage_records_feature_code", table_name="usage_records")
    op.drop_index("ix_usage_records_user_id", table_name="usage_records")
    op.drop_index("ix_usage_records_request_id", table_name="usage_records")
    op.drop_table("usage_records")
    op.drop_index("ix_model_sale_prices_billing_model_id", table_name="model_sale_prices")
    op.drop_table("model_sale_prices")
    op.drop_index("ix_model_cost_prices_billing_model_id", table_name="model_cost_prices")
    op.drop_table("model_cost_prices")
    op.drop_index("uq_wallet_transactions_order_no", table_name="wallet_transactions")
    op.drop_index("uq_wallet_transactions_request_id", table_name="wallet_transactions")
    op.drop_index("ix_wallet_transactions_user_id", table_name="wallet_transactions")
    op.drop_table("wallet_transactions")
    op.drop_index("ix_credit_wallets_user_id", table_name="credit_wallets")
    op.drop_table("credit_wallets")
    op.drop_index("ix_billing_models_model_name", table_name="billing_models")
    op.drop_table("billing_models")
    op.drop_table("users")
