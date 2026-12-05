-- Validation against MySQL
SELECT COUNT(*) AS total_rows, SUM(txn_count) AS total_count,
       SUM(amount) AS total_amount
FROM toll.toll_curated;

-- State share of amount
SELECT state, SUM(amount) AS total_amount,
       ROUND(100 * SUM(amount) / SUM(SUM(amount)) OVER (), 1) AS share_pct
FROM toll.toll_curated
GROUP BY state
ORDER BY total_amount DESC;