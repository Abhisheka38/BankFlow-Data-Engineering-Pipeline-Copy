SELECT *
FROM gold.vw_executive_kpis;

SELECT

    branch_name,

    province,

    active_accounts,

    active_account_balance,

    balance_rank

FROM gold.vw_branch_performance

ORDER BY balance_rank, branch_id

LIMIT 10;

SELECT

    customer_segment,

    SUM(total_customers)
        AS total_customers,

    SUM(active_account_balance)
        AS total_balance,

    ROUND(

        100.0 * SUM(total_customers)

        / NULLIF(
            SUM(SUM(total_customers)) OVER (),
            0
        ),

        2

    ) AS customer_percentage

FROM gold.vw_customer_segmentation

GROUP BY customer_segment

ORDER BY total_balance DESC;

SELECT

    month_start,

    total_transactions,

    transaction_volume,

    net_transaction_flow,

    transaction_success_rate,

    month_over_month_growth_pct

FROM gold.vw_monthly_transactions

ORDER BY month_start;

SELECT

    loan_type,

    SUM(total_loans) AS total_loans,

    SUM(defaulted_loans) AS defaulted_loans,

    SUM(total_loan_principal)
        AS total_principal,

    ROUND(

        100.0 * SUM(defaulted_loans)

        / NULLIF(SUM(total_loans), 0),

        2

    ) AS defaulted_loan_percentage

FROM gold.vw_loan_portfolio

GROUP BY loan_type

ORDER BY total_principal DESC;

SELECT

    account_type,

    SUM(total_accounts) AS total_accounts,

    SUM(active_accounts) AS active_accounts,

    SUM(active_account_balance)
        AS total_active_balance,

    ROUND(

        SUM(active_account_balance)

        / NULLIF(SUM(active_accounts), 0),

        2

    ) AS average_active_balance

FROM gold.vw_account_portfolio

GROUP BY account_type

ORDER BY total_active_balance DESC;

SELECT

    province,

    SUM(active_accounts)
        AS active_fixed_deposits,

    SUM(active_account_balance)
        AS fixed_deposit_balance

FROM gold.vw_account_portfolio

WHERE account_type = 'Fixed Deposit'

GROUP BY province

ORDER BY fixed_deposit_balance DESC;

SELECT

    month_start,

    total_payments,

    successful_payments,

    failed_payments,

    total_realized_payments,

    payment_success_rate

FROM gold.vw_monthly_payments

ORDER BY month_start;

