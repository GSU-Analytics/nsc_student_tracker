SELECT DISTINCT k.pidm
FROM edwprd.sdmcohortfr_us ch

LEFT JOIN edwprd.edwkeys k
ON ch.whkey = k.whkey
AND k.active_ind = 'A'

LEFT JOIN edwprd.sdstudemog d
ON ch.whkey = d.whkey
AND d.census_type = 'C'
AND ch.term = d.term

LEFT JOIN (
    SELECT DISTINCT
        goremal_pidm pidm,
        GOREMAL_EMAIL_ADDRESS email 
    FROM goremal@edw_banner_reporting emal
    WHERE GOREMAL_EMAIL_ADDRESS LIKE '%gsu.edu'
    AND GOREMAL_EMAL_CODE = 'GSU'
    AND GOREMAL_PREFERRED_IND = 'Y'
) emal
ON k.pidm = emal.pidm

LEFT JOIN (
    SELECT 
        MAX(m.term) OVER (PARTITION BY m.whkey) max_term,
        m.term,
        m.whkey,
        m.student_level,
        col.stvcoll_desc college,
        maj.stvmajr_desc major,
        ROW_NUMBER() OVER (PARTITION BY m.whkey ORDER BY m.term DESC) rn
    FROM edwprd.sdstumain m
    LEFT JOIN stvmajr@edw_banner_reporting maj
    ON m.major = maj.stvmajr_code
    LEFT JOIN stvcoll@edw_banner_reporting col
    ON m.college = col.stvcoll_code
    WHERE m.census_type = 'C'
    ORDER BY m.whkey, m.term DESC
) m
ON ch.whkey = m.whkey
AND rn = 1

LEFT JOIN (
    SELECT 
        SHRTGPA_PIDM pidm,
        SUM(SHRTGPA_HOURS_EARNED) hours_earned
    FROM shrtgpa@edw_banner_reporting gpa
    WHERE gpa.shrtgpa_levl_code = 'US' 
    AND gpa.shrtgpa_term_code != '000000'
    AND gpa.shrtgpa_term_code >= '201908'
    GROUP BY SHRTGPA_PIDM
) cred
ON k.pidm = cred.pidm

LEFT JOIN (
    SELECT 
        shrtgpa_pidm pidm,
        ROUND(SUM(shrtgpa_quality_points) / SUM(shrtgpa_gpa_hours), 2) inst_gpa
    FROM shrtgpa@edw_banner_reporting gpa
    WHERE shrtgpa_term_code != '000000'
    AND SHRTGPA_GPA_TYPE_IND = 'I'
    AND shrtgpa_levl_code = 'US'
    AND shrtgpa_gpa_hours > 0
    AND shrtgpa_term_code >= '201908'
    GROUP BY shrtgpa_pidm
) igpa
ON k.pidm = igpa.pidm

LEFT JOIN (
    SELECT 
        shrtgpa_pidm pidm,
        ROUND(SUM(shrtgpa_quality_points) / SUM(shrtgpa_gpa_hours), 2) cum_gpa
    FROM shrtgpa@edw_banner_reporting gpa
    WHERE shrtgpa_term_code != '000000'
    AND shrtgpa_levl_code = 'US'
    AND shrtgpa_gpa_hours > 0
    AND shrtgpa_term_code >= '201908'
    GROUP BY shrtgpa_pidm
) cgpa
ON k.pidm = cgpa.pidm

LEFT JOIN (
    SELECT
        t.tbraccd_term_code term,
        k.pidm,
        s.spriden_id AS pantherid,
        SUM(t.tbraccd_balance) AS balance
    FROM tbraccd@edw_banner_reporting t
    JOIN spriden@edw_banner_reporting s
    ON tbraccd_pidm = spriden_pidm
    JOIN edwprd.edwkeys k
    ON tbraccd_pidm = k.pidm
    WHERE s.spriden_change_ind IS NULL
    AND t.tbraccd_term_code BETWEEN '201908' AND '202408'
    GROUP BY 
        t.tbraccd_term_code,
        k.pidm,
        s.spriden_id
    HAVING SUM(t.tbraccd_balance) > 0
) balance
ON k.pidm = balance.pidm 
AND m.max_term = balance.term

LEFT JOIN (
    SELECT 
        sap.RORSAPR_PIDM pidm, 
        sap.rorsapr_term_code sap_term,
        sv.rtvsapr_desc sap_status
    FROM rorsapr@edw_banner_link sap
    JOIN rtvsapr@edw_banner_link sv
    ON sap.rorsapr_sapr_code = sv.rtvsapr_code
) sap
ON k.pidm = sap.pidm
AND m.max_term = sap.sap_term 

LEFT JOIN (
    SELECT 
        e.SHRTTRM_PIDM pidm, 
        e.shrttrm_term_code astd_term,
        av.stvastd_desc astd_status
    FROM stvastd@edw_banner_link av
    JOIN shrttrm@edw_banner_link e
    ON  av.stvastd_code = e.shrttrm_astd_code_end_of_term
) astd
ON k.pidm = astd.pidm
AND m.max_term = astd.astd_term

WHERE ch.term BETWEEN '201908' AND '202308'
AND FT_PT_IND = 'FT';