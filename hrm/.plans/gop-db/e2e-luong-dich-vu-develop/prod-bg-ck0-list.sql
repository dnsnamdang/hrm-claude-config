with a_lines as (
  select p.wr_service_quotation_id qid, 'dev' k from wr_service_quotation_products p where abs(p.total_cost-(p.total_sell_engineering_work-p.discount_cost))>1
  union all select i.wr_service_quotation_id, 'item' from wr_service_quotation_product_items i where abs(i.total_cost-(i.total_sell_price-i.discount_cost))>1
  union all select s.wr_service_quotation_id, 'svc' from wr_service_quotation_product_services s where abs(s.total_cost-(s.total_sell_price-s.discount_cost))>1
),
a as (select qid, sum(k='dev') a_dev, sum(k='item') a_item, sum(k='svc') a_svc from a_lines group by qid),
bs as (
  select s.wr_service_quotation_id qid, count(*) b_svc,
    sum((s.price*s.quantity*if(e.type in ('ncck','new'),0,c.old_customer_discount_percent)/100) - s.discount_cost) d_disc,
    sum(((s.price*s.quantity*if(e.type in ('ncck','new'),0,c.old_customer_discount_percent)/100) - s.discount_cost)*s.vat_percent/100) d_vat
  from wr_service_quotation_extend_product_services s join wr_service_quotation_extend_products e on e.id=s.wr_service_quotation_extend_product_id
  join wr_service_quotations q on q.id=s.wr_service_quotation_id join companies c on c.id=q.company_id
  where q.created_at>='2026-12-07' and abs(s.sale_percent - if(e.type in ('ncck','new'),0,c.old_customer_discount_percent))>0.001
  group by s.wr_service_quotation_id),
bi as (
  select i.wr_service_quotation_id qid, count(*) b_item,
    sum(i.price*i.qty*c.old_customer_discount_supplies_percent/100 - i.discount_cost) d_disc,
    sum((i.price*i.qty*c.old_customer_discount_supplies_percent/100 - i.discount_cost)*i.vat_percent/100) d_vat
  from wr_service_quotation_extend_product_service_items i join wr_service_quotation_extend_product_services s on s.id=i.wr_service_quotation_extend_product_service_id
  join wr_service_quotations q on q.id=i.wr_service_quotation_id join companies c on c.id=q.company_id
  where q.created_at>='2026-12-07' and abs(i.sale_percent - c.old_customer_discount_supplies_percent)>0.001
  group by i.wr_service_quotation_id),
ids as (select qid from a union select qid from bs union select qid from bi)
select q.id, q.code, q.type, co.code company, concat(ei.fullname,' (',q.created_by,')') creator, date_format(q.created_at,'%d/%m %H:%i') created, q.status,
  ifnull(a.a_dev,0) a_dev, ifnull(a.a_item,0) a_item, ifnull(a.a_svc,0) a_svc, ifnull(bs.b_svc,0) b_svc, ifnull(bi.b_item,0) b_item,
  q.total_after_vat cur_total,
  round(q.total_after_vat - ifnull(bs.d_disc,0) - ifnull(bs.d_vat,0) - ifnull(bi.d_disc,0) - ifnull(bi.d_vat,0)) new_total,
  (select group_concat(concat(ct.id,':',ct.status)) from wr_service_contracts ct where ct.wr_service_quotation_id=q.id) contracts
from ids join wr_service_quotations q on q.id=ids.qid
left join a on a.qid=q.id left join bs on bs.qid=q.id left join bi on bi.qid=q.id
left join companies co on co.id=q.company_id
left join employees em on em.id=q.created_by left join employee_infos ei on ei.id=em.employee_info_id
where q.created_at>='2026-10-01'
order by q.type, q.created_at;
