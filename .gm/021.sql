-- ordered
-- Trap: NULL in a comparison. AgreementType <> 'Standard Contract' is unknown (not true) for the loans with no agreement type, so they silently drop out of "everything else".
SELECT
    substr(ApprovedOn, 1, 4) AS yr,
    count(*) AS loans,
    count(*) FILTER (WHERE AgreementType IS DISTINCT FROM 'Standard Contract') AS not_framework,
    coalesce(sum(AmountLent) FILTER (WHERE AgreementType IS DISTINCT FROM 'Standard Contract'), 0) AS not_framework_money
FROM loans
GROUP BY yr
ORDER BY yr DESC;
