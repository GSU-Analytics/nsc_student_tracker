/*
This code creates the StudentTracker query file for uploading to the FTP site 
of the National Student Clearinghouse (NSC) at: https://www.studentclearinghouse.org/

Reference document for creating and submitting an NSC StudentTracker file at: 
https://studentclearinghouse.info/onestop/wp-content/uploads/STCU_User_Manual.pdf

This query is run against the WPRD database. Do not run this query against another database or it will fail.

Define the Population:
- The pop subquery should return an identifier (e.g., PIDM, WHKEY) for each student in the population.
- The population is generally defined by a specific term and census date.
- Join to the main student table to include only students who are actively enrolled.
- Filter the records based on relevant criteria, such as student attributes and census type.
*/


SELECT *
FROM (
    SELECT 'D1' AS h1,
    '' AS "001574",
    SUBSTR(i.spriden_first_name, 1, 20) AS "00",
    CASE
        WHEN SUBSTR(i.spriden_mi, 1, 1) IN ('.', '-', ',') THEN NULL
        ELSE SUBSTR(i.spriden_mi, 1, 1)
    END AS "georgia state university",
    
    SUBSTR(i.spriden_last_name, 1, 20) AS "20240718", -- <<< Change to today's date (YYYYMMDD)
    
    CASE
        WHEN (
            i.spriden_last_name LIKE '%Jr' OR i.spriden_last_name LIKE '%Jr.' OR 
            i.spriden_last_name LIKE '%Sr' OR i.spriden_last_name LIKE '%Sr.' OR 
            i.spriden_last_name LIKE '%I' OR i.spriden_last_name LIKE '%V' OR 
            i.spriden_last_name LIKE '%,%' OR 
            (i.spriden_last_name LIKE '%.%' AND SUBSTR(i.spriden_last_name, 1, 3) <> 'St.') OR
            LENGTH(p.spbpers_name_suffix) > 3
        ) THEN '*** - ' || p.spbpers_name_suffix
        WHEN p.spbpers_name_suffix IN ('JR', 'JR.', 'Jr.', 'jr', 'jr.', 'Jr,', 'Jr.,', 'J.r.', 'Junior') THEN 'Jr'
        WHEN p.spbpers_name_suffix IN ('SR', 'SR.', 'Sr.', 'sr', 'sr.', 'Sr,', 'Sr.,', 'Senior') THEN 'Sr'
        WHEN p.spbpers_name_suffix IN ('11', 'll', 'ii', '2nd', '2', 'Ii') THEN 'II'
        WHEN p.spbpers_name_suffix IN ('111', 'lll', 'lii', 'iii', '3rd', '3', 'III``', 'Iii') THEN 'III'
        WHEN p.spbpers_name_suffix IN ('IIII', '4th', 'I V', 'iv', 'Iv', 'lV', 'lv', 'IV.', '4') THEN 'IV'
        WHEN p.spbpers_name_suffix IN ('None', 'none', '?fix', 'BS', 'ESQ', 'Esq', 'Esq.', 'Sir', '`', 'I', 'Mr', 'Mr.', 'mr', 'Miss', 'Miss.', 'miss', 'ms', 'Ms', 'ms.', 'Ms.', 'Mrs.', 'Mrs', 'MS', 'BA', 'JD', 'J.D.', 'MBA', 'CPA', 'MSc', 'MSC', 'MA', 'MSW', 'M.S.W.', 'PHD', 'PhD', 'Ph.D.', 'RN', 'R.N.', 'DDS', 'MD', 'M.D.', 'Md', 'Dr.', 'RET', 'N/A', 'n/a', 'xx', 'Ahmaad') THEN NULL
        WHEN p.spbpers_name_suffix LIKE '%?%' THEN NULL
        WHEN LOWER(p.spbpers_name_suffix) IN ('miss', 'mis.', 'miss.', 'mrs', 'mrs.', 'mr', 'mr.') THEN NULL
        WHEN i.spriden_last_name = p.spbpers_name_suffix THEN NULL
        ELSE p.spbpers_name_suffix
    END AS se, -- Clean these in Excel after running
    
    CASE
        WHEN p.spbpers_pidm = '3911898' THEN '19831107' -- Random miscode
        WHEN p.spbpers_pidm = '4275701' THEN '19900227' -- Random miscode
        ELSE TO_CHAR(p.spbpers_birth_date, 'YYYYMMDD')
    END AS i,
            
    TO_CHAR(pop.load_date, 'YYYYMMDD') AS "delete hdng and those to right", -- This is the census date, if census_type = 'C'
    '' AS xx1,
    '001574' AS xx2, -- School code
    '00' AS xx3,
    k.pidm AS xx4
    
    FROM edwprd.edwkeys k
    
    -- The pop subquery join below defines your population of students.
    -- The pop subquery should return an identifier (PIDM, WHKEY), and
    -- a date for each record of when to begin searching. Generally, this can be
    -- the census date of a term.
    -- Replace the code inside the join with your population-defining code.
    
    JOIN (
        SELECT m.*
        FROM edwprd.sdstumain m
        JOIN edwprd.edwkeys k 
        ON m.whkey = k.whkey AND k.active_ind = 'A'
        
        JOIN (
            SELECT DISTINCT
                   s.sgrsatt_pidm, MIN(s.sgrsatt_atts_code) AS min_code
            FROM sgrsatt@edw_banner_reporting s
            WHERE s.sgrsatt_atts_code LIKE '__SA'
              AND s.sgrsatt_atts_code NOT IN ('OTSA', 'LPSA')
              AND s.sgrsatt_atts_code <> '19SA'
            GROUP BY s.sgrsatt_pidm
        ) ssa
        ON k.pidm = ssa.sgrsatt_pidm 
        AND SUBSTR(m.term, 3, 2) = SUBSTR(ssa.min_code, 1, 2) 
        AND SUBSTR(m.term, 5, 2) = '08'
                
        WHERE m.census_type = 'C' -- Census date should be 'C' generally
    ) pop
    ON k.whkey = pop.whkey
    
    JOIN spbpers@edw_banner_reporting p
    ON p.spbpers_pidm = k.pidm
    
    JOIN spriden@edw_banner_reporting i
    ON i.spriden_pidm = k.pidm AND i.spriden_change_ind IS NULL
    
    WHERE k.active_ind = 'A'
    
    -- The following criteria eliminate records that cause the query file to be 
    -- rejected by the NSC StudentTracker system.
    
    AND LENGTH(SUBSTR(i.spriden_first_name, 1, 20)) >= 2
    AND i.spriden_first_name IS NOT NULL
    AND i.spriden_first_name NOT IN ('.', 'NFN')
    AND i.spriden_last_name IS NOT NULL
    AND i.spriden_last_name NOT IN ('.')
    AND p.spbpers_birth_date IS NOT NULL
) p

ORDER BY p.se ASC;
