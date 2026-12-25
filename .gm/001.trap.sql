-- Naive: adds the columns up as they come. A status in which a column holds no amount at all gets a blank where the slide wants 0.
select Status, count(*), sum(AmountAsked), sum(AmountLent), round(sum(AmountPaid)*100.0/sum(AmountLent),1) from loans group by Status order by 2 desc
