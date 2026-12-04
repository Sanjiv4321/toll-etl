USE toll;

DROP TABLE IF EXISTS fact_toll, dim_plaza, dim_state, dim_month;

CREATE TABLE dim_state (
    state_id INT AUTO_INCREMENT PRIMARY KEY,
    state_name VARCHAR(100) UNIQUE
);
INSERT INTO dim_state (state_name)
SELECT DISTINCT state FROM stg_toll;

CREATE TABLE dim_plaza (
    plaza_id INT AUTO_INCREMENT PRIMARY KEY,
    plaza_name VARCHAR(255),
    state_id INT,
    UNIQUE (plaza_name, state_id),
    FOREIGN KEY (state_id) REFERENCES dim_state(state_id)
);
INSERT INTO dim_plaza (plaza_name, state_id)
SELECT DISTINCT t.plaza, s.state_id
FROM stg_toll t JOIN dim_state s ON s.state_name = t.state;

CREATE TABLE dim_month (
    month_key DATE PRIMARY KEY,
    month_label VARCHAR(10)
);
INSERT INTO dim_month
SELECT DISTINCT CAST(month AS DATE),
       DATE_FORMAT(CAST(month AS DATE), '%b-%Y')
FROM stg_toll;

CREATE TABLE fact_toll (
    plaza_id INT,
    month_key DATE,
    txn_count BIGINT,
    amount DECIMAL(15,2),
    PRIMARY KEY (plaza_id, month_key),
    FOREIGN KEY (plaza_id) REFERENCES dim_plaza(plaza_id),
    FOREIGN KEY (month_key) REFERENCES dim_month(month_key)
);
INSERT INTO fact_toll
SELECT p.plaza_id, CAST(t.month AS DATE), t.txn_count, t.amount
FROM stg_toll t
JOIN dim_state s ON s.state_name = t.state
JOIN dim_plaza p ON p.plaza_name = t.plaza AND p.state_id = s.state_id;

SELECT COUNT(*) AS fact_rows, COUNT(DISTINCT plaza_id) AS plazas,
       SUM(txn_count) AS total_count, SUM(amount) AS total_amount
FROM fact_toll;