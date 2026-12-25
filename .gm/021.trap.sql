-- Naive: <> never returns true for a NULL, so loans with no agreement type are not counted as "not framework".
SELECT substr(ApprovedOn, 1, 4) AS yr,
       count(*),
       sum(CASE WHEN AgreementType <> 'Standard Contract' THEN 1 ELSE 0 END),
       sum(CASE WHEN AgreementType <> 'Standard Contract' THEN AmountLent ELSE 0 END)
FROM loans
GROUP BY yr
ORDER BY yr DESC;
