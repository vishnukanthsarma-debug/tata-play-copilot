# tata-play-copilot

## Part A: Data cleaning and SQL

### Audit of the raw data
- subscribers.csv: 2,415 rows, 17 columns. recharges.csv: 13,055 rows, 6 columns.
- Duplicates: 15 exact duplicate subscriber rows and 60 duplicate recharge rows.
- Missing values: age 99, payment_mode 116, next_cycle_recharge_inr 516.
- Messy values: 22 city spellings, 6 auto_renew spellings, 366 recharge amounts stored as text (e.g. "INR 799"), 10 recharge rows whose subscriber does not exist, and 6 impossible ages (0, -1, 150, 999).

### Cleaning decisions
| Problem | What I did | Why |
|---|---|---|
| Duplicate rows | Dropped exact duplicates | They would double-count revenue and subscribers |
| City spellings | Mapped old and alternate names to 7 standard cities | The same city must group together |
| auto_renew | Mapped Y/yes/Yes to Yes and N/no/No to No | Two values only |
| Impossible ages | Set to missing | Cannot know the true age |
| Unknown subscribers | Removed those recharge rows | They cannot be linked to anyone |
| Text amounts | Rebuilt from the subscriber's monthly recharge | The row is a normal recharge written badly |
| Status spellings | Lower-cased | success, failed and pending only |
| Missing values | Left as they are | Part B decides how to handle them. A blank next-cycle recharge means the subscriber churned, so filling it would be wrong |

### Results after cleaning
- 2,400 subscribers and 12,985 recharges. 514 subscribers churned (21.42%).
- Recharge status: success 11,442, failed 1,422, pending 121.
- Total successful recharge amount: INR 6,457,573.
- Q1: Premium earns the most revenue, INR 1,471,199 from 339 subscribers.
- Q2: 76 subscribers never had a successful recharge, 68 of them with tenure 0.
  Q3: ranking subscribers by total successful recharge within each city gives many ties at the top. Bengaluru has 10 subscribers tied at rank 1 (INR 6,876 each). RANK and DENSE_RANK give them all 1, while ROW_NUMBER numbers them 1 to 10 using subscriber_id as the tie-breaker.
- Q4: subscriber TP00010 has a running total of INR 2,490 over 5 recharges.

### How to run


python generate_data.py
python src/part_a_clean.py