/*
This base query returns PIDM values for the population of students 
to include in the Student Tracker request. 

Example: Fetches PIDM values for all Fall 2023 applicants.
*/

SELECT k.pidm
FROM edwprd.sdapplicants_ug a
JOIN edwprd.edwkeys k ON a.whkey = k.whkey
WHERE a.term = '202308';