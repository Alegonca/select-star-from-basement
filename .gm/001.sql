-- ordered
-- Trap: SUM over a group where every amount in the column is NULL gives NULL, not 0. Which column has such a group depends on the copy of the records (the requested amounts in one, the paid amounts in another), so every total is guarded.
-- Second trap avoided by wording: the share is a ratio of sums, not an average of per-loan ratios.
SELECT
    Status,
    count(*) AS loans,
    coalesce(sum(AmountAsked), 0) AS requested_money,
    coalesce(sum(AmountLent), 0) AS approved_money,
    coalesce(round(coalesce(sum(AmountPaid), 0) * 100.0 / sum(AmountLent), 1), 0) AS pct_paid
FROM loans
GROUP BY Status
ORDER BY loans DESC;
