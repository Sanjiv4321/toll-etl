USE toll;

-- 1. Reporting coverage by month
SELECT m.month_label, COUNT(f.txn_count) AS plazas_reporting,
       SUM(f.txn_count IS NULL) AS missing
FROM fact_toll f JOIN dim_month m USING (month_key)
GROUP BY m.month_key, m.month_label ORDER BY m.month_key;

-- 2. Count and amount that disagree
SELECT COUNT(*) AS mismatched
FROM fact_toll
WHERE (txn_count IS NULL) <> (amount IS NULL)
   OR (txn_count = 0 AND amount > 0)
   OR (txn_count > 0 AND amount = 0);

-- 3. Top 10 plazas by amount
SELECT p.plaza_name, s.state_name, SUM(f.amount) AS total_amount,
       COUNT(f.amount) AS months_reported
FROM fact_toll f
JOIN dim_plaza p USING (plaza_id)
JOIN dim_state s USING (state_id)
GROUP BY p.plaza_id, p.plaza_name, s.state_name
ORDER BY total_amount DESC LIMIT 10;

-- 4. State totals and share
SELECT s.state_name, SUM(f.amount) AS total_amount,
       ROUND(100 * SUM(f.amount) / SUM(SUM(f.amount)) OVER (), 1) AS share_pct
FROM fact_toll f
JOIN dim_plaza p USING (plaza_id)
JOIN dim_state s USING (state_id)
GROUP BY s.state_name ORDER BY total_amount DESC;

-- 5. Month-on-month change, plazas with all 10 months only
WITH complete AS (
    SELECT plaza_id FROM fact_toll
    GROUP BY plaza_id HAVING COUNT(amount) = 10
), monthly AS (
    SELECT month_key, SUM(amount) AS total_amount, COUNT(*) AS plazas
    FROM fact_toll JOIN complete USING (plaza_id)
    GROUP BY month_key
)
SELECT month_key, plazas, total_amount,
       ROUND(100 * (total_amount / LAG(total_amount) OVER (ORDER BY month_key) - 1), 1)
           AS change_pct
FROM monthly ORDER BY month_key;