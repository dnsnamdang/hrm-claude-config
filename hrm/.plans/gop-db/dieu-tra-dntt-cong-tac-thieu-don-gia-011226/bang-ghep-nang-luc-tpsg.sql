with bad as (
select h.id hid, ei.id info_id, ei.code, ei.fullname, h.working_position_id wp, h.rank_id, h.competency_id, c.name old_comp, r.name old_rank, h.p2_salary, h.start_date, h.end_date,
 upper(trim(regexp_replace(c.name, '^(TPV_|TPSG_)?(CNV-)?', ''))) core, (c.name like '%CNV-%') is_cnv
from employee_salary_histories h join employee_infos ei on ei.id=h.employee_info_id
join competencies c on c.id=h.competency_id left join ranks r on r.id=h.rank_id
where ei.company_id=4 and c.company_id<>4 and h.deleted_at is null and h.start_date<='2026-12-01' and (h.end_date is null or h.end_date>='2026-12-01')),
cand as (
select distinct w.working_position_id wp, gc.competency_id, nc.name comp_name, gc.rank_id, nr.name rank_name, gc.competency_p2,
 upper(trim(regexp_replace(nc.name, '^(TPV_|TPSG_)?(CNV-)?', ''))) core, (nc.name like '%CNV-%') is_cnv
from decision_regulation_salary_rank_group_competencies gc
join decision_regulation_salary_rank_group_working_positions w on w.decision_regulation_salary_rank_group_id=gc.decision_regulation_salary_rank_group_id
join competencies nc on nc.id=gc.competency_id left join ranks nr on nr.id=gc.rank_id
where gc.decision_regulation_salary_all_id=15)
select b.hid, b.code, b.fullname, b.wp, b.old_comp, b.old_rank, b.p2_salary,
 (select count(*) from cand x where x.wp=b.wp) n_wp,
 (select group_concat(concat(x.competency_id,':',x.comp_name,'|',ifnull(x.rank_name,'-'),'|p2=',x.competency_p2) separator ' ; ') from cand x where x.wp=b.wp and x.core=b.core and x.is_cnv=b.is_cnv) match_name,
 (select group_concat(concat(x.competency_id,':',x.comp_name) separator ' ; ') from cand x where x.wp=b.wp and x.competency_p2=b.p2_salary) match_p2
from bad b order by b.fullname;
