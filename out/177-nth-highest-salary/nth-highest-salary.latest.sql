CREATE FUNCTION getNthHighestSalary(N INT) RETURNS INT
BEGIN
declare valOffset INT;
set valOffset = N-1;
    RETURN (
        select (
            select salary
            from Employee
            group by salary
            order by salary desc
            limit 1 offset valOffset
        )
        as SecondHighestSalary
    );
END