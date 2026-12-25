-- Known-good alternative: no join at all, EXISTS and NOT EXISTS per loan.
select r.Type, count(*),
  count_if(r.Island::int = 1),
  count_if(exists (select 1 from loan_countries rc join countries c using (CountryID) where rc.LoanID = r.LoanID and c.Island = 1)),
  count_if(exists (select 1 from loan_countries rc where rc.LoanID = r.LoanID)
       and not exists (select 1 from loan_countries rc left join countries c using (CountryID) where rc.LoanID = r.LoanID and (c.Island is null or c.Island <> 1)))
from loans r group by r.Type
