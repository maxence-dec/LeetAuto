# Write your MySQL query statement below

SELECT score, DENSE_RANK() OVER (ORDER BY Score DESC) AS 'rank'
FROM Scores
;

#select a.score, count(distinct(b.score)) as 'rank'
#from Scores a
#    left join (select distinct score from Scores) b on a.score <= b.score
#group by a.id
#order by a.score desc;

#with distinct_scores as (
#    select distinct score from Scores
#),
#ranked as (
#    select d1.score, count(d2.score) as rnk
#    from distinct_scores d1
#    left join distinct_scores d2 on d1.score <= d2.score
#    group by d1.score
#)
#select s.score, r.rnk as "rank"
#from Scores s
#join ranked r on s.score = r.score
#order by s.score desc;