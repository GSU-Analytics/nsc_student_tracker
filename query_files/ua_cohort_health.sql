---25377--
SELECT DISTINCT k.pidm
from edwprd.sdmcohortfr_ua ch

left join edwprd.edwkeys k
on ch.whkey = k.whkey
and k.active_ind = 'A'

left join edwprd.sdstudemog d
on ch.whkey = d.whkey
and d.census_type = 'C'
and ch.term = d.term

left join (
    select
        distinct
        goremal_pidm pidm,
        GOREMAL_EMAIL_ADDRESS email 
    from goremal@edw_banner_reporting emal
    where GOREMAL_EMAIL_ADDRESS like '%gsu.edu'
    and GOREMAL_EMAL_CODE = 'GSU'
    and GOREMAL_PREFERRED_IND = 'Y'
    ) emal
on k.pidm = emal.pidm

left join (
    select 
        max(m.term) over (partition by m.whkey) max_term,
        m.term,
        m.whkey,
        m.student_level,
        col.stvcoll_desc college,
        maj.stvmajr_desc major,
        row_number() over (partition by m.whkey order by m.term desc) rn
        
    from edwprd.sdstumain m
    
    left join stvmajr@edw_banner_reporting maj
    on m.major = maj.stvmajr_code
    
    left join stvcoll@edw_banner_reporting col
    on m.college = col.stvcoll_code
    
    where m.census_type = 'C'
    order by m.whkey, m.term desc
 ) m
on ch.whkey = m.whkey
and rn = 1

left join (
    SELECT 
        SHRTGPA_PIDM pidm,
        sum(SHRTGPA_HOURS_EARNED) hours_earned
    
    FROM shrtgpa@edw_banner_reporting gpa
    WHERE gpa.shrtgpa_levl_code = 'UA' 
    AND gpa.shrtgpa_term_code != '000000'
    AND gpa.shrtgpa_term_code >= '201908'
    AND gpa.SHRTGPA_GPA_TYPE_IND = 'I'
    group by SHRTGPA_PIDM
) cred
on k.pidm = cred.pidm

left join (
    SELECT 
        shrtgpa_pidm pidm,
        round(sum(shrtgpa_quality_points) / sum(shrtgpa_gpa_hours),2) inst_gpa
    from shrtgpa@edw_banner_reporting gpa
    where shrtgpa_term_code != '000000'
    AND SHRTGPA_GPA_TYPE_IND = 'I'
    AND shrtgpa_levl_code = 'UA'
    AND shrtgpa_gpa_hours > 0
    AND shrtgpa_term_code >= '201908'
    group by shrtgpa_pidm
) igpa
on k.pidm = igpa.pidm

left join (
    SELECT 
        shrtgpa_pidm pidm,
        round(sum(shrtgpa_quality_points) / sum(shrtgpa_gpa_hours),2) cum_gpa
    from shrtgpa@edw_banner_reporting gpa
    where shrtgpa_term_code != '000000'
    AND shrtgpa_levl_code = 'UA'
    AND shrtgpa_gpa_hours > 0
    AND shrtgpa_term_code >= '201908'
    group by shrtgpa_pidm
) cgpa
on k.pidm = cgpa.pidm



left join (
        select
        t.tbraccd_term_code term,
        k.pidm,
        s.spriden_id as pantherid,
        sum(t.tbraccd_balance) as balance
        
    from tbraccd@edw_banner_reporting t
    join spriden@edw_banner_reporting s
    on tbraccd_pidm = spriden_pidm
    
    join edwprd.edwkeys k
    on tbraccd_pidm = k.pidm
    
    where s.spriden_change_ind is null
    and t.tbraccd_term_code between '201908' and '202408' --This line can be excluded if you want to pull in past term balances as well
    
    group by 
        t.tbraccd_term_code,
        k.pidm,
        s.spriden_id
    having sum(t.tbraccd_balance)>0
 ) balance
 on k.pidm = balance.pidm 
 and m.max_term = balance.term
 
 left join (
    select 
        sap.RORSAPR_PIDM pidm, 
        sap.rorsapr_term_code sap_term,
        sv.rtvsapr_desc sap_status
    from rorsapr@edw_banner_link sap
    
    JOIN rtvsapr@edw_banner_link sv
    on sap.rorsapr_sapr_code = sv.rtvsapr_code
) sap
on k.pidm = sap.pidm
and m.max_term = sap.sap_term 

left join (
    select 
        e.SHRTTRM_PIDM pidm, 
        e.shrttrm_term_code astd_term,
        av.stvastd_desc astd_status
    from stvastd@edw_banner_link av
    
    JOIN shrttrm@edw_banner_link e
    on  av.stvastd_code = e.shrttrm_astd_code_end_of_term
) astd
on k.pidm = astd.pidm
and m.max_term = astd.astd_term


where ch.term between '201908' and '202308'
and FT_PT_IND = 'FT';
