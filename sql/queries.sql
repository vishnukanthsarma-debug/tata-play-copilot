-- Q1: Revenue by plan (successful recharges only)
SELECT p.plan_name,
       SUM(r.amount_inr)               AS total_revenue_inr,
       ROUND(AVG(r.amount_inr), 2)     AS avg_recharge_inr,
       COUNT(DISTINCT r.subscriber_id) AS distinct_subscribers
FROM recharges r
JOIN subscribers s ON s.subscriber_id = r.subscriber_id
JOIN plans p       ON p.plan_id = s.plan_id
WHERE r.status = 'success'
GROUP BY p.plan_name
ORDER BY total_revenue_inr DESC;

-- Q2: Subscribers who never had a successful recharge
SELECT s.subscriber_id, s.tenure_months, s.city, s.plan_id
FROM subscribers s
LEFT JOIN recharges r
       ON r.subscriber_id = s.subscriber_id AND r.status = 'success'
WHERE r.recharge_id IS NULL
ORDER BY s.subscriber_id;

-- Q3: Rank subscribers by total successful recharge amount within each city
WITH totals AS (
    SELECT s.city, s.subscriber_id, SUM(r.amount_inr) AS total_inr
    FROM subscribers s
    JOIN recharges r ON r.subscriber_id = s.subscriber_id AND r.status = 'success'
    GROUP BY s.city, s.subscriber_id
)
SELECT city, subscriber_id, total_inr,
       RANK()       OVER (PARTITION BY city ORDER BY total_inr DESC) AS rnk,
       DENSE_RANK() OVER (PARTITION BY city ORDER BY total_inr DESC) AS dense_rnk,
       ROW_NUMBER() OVER (PARTITION BY city ORDER BY total_inr DESC, subscriber_id) AS row_num
FROM totals
ORDER BY city, row_num;

-- Q4: Running total of successful recharges for TP00010
SELECT subscriber_id, recharge_id, recharge_date, amount_inr,
       SUM(amount_inr) OVER (ORDER BY recharge_date, recharge_id) AS running_total_inr
FROM recharges
WHERE subscriber_id = 'TP00010' AND status = 'success'
ORDER BY recharge_date, recharge_id;