-- Shadow for 016. The one loan without a usable region name may also carry a region code that pairs with nothing, and a query that pairs codes with names is then never tried on it.
-- Here its code is a clean one.
-- say: Your query would stop counting every loan exactly once if the loan without a usable region name came with a tidy region code.
UPDATE loans SET RegionCode = 'STAT' WHERE LoanID = '7906-15377';
