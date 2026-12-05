USE toll;

INSERT IGNORE INTO dim_state (state_name)
SELECT DISTINCT state FROM stg_toll;

INSERT IGNORE INTO dim_plaza (plaza_name, state_id)
SELECT DISTINCT t.plaza, s.state_id
FROM stg_toll t JOIN dim_state s ON s.state_name = t.state;

INSERT IGNORE INTO dim_month
SELECT DISTINCT CAST(month AS DATE), DATE_FORMAT(CAST(month AS DATE), '%b-%Y')
FROM stg_toll;

INSERT INTO fact_toll (plaza_id, month_key, txn_count, amount)
SELECT p.plaza_id, CAST(t.month AS DATE), t.txn_count, t.amount
FROM stg_toll t
JOIN dim_state s ON s.state_name = t.state
JOIN dim_plaza p ON p.plaza_name = t.plaza AND p.state_id = s.state_id
ON DUPLICATE KEY UPDATE txn_count = t.txn_count, amount = t.amount;

SELECT COUNT(*) AS fact_rows, SUM(txn_count) AS total_count FROM fact_toll;