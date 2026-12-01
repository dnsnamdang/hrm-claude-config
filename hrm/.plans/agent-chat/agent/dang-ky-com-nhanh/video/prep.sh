#!/usr/bin/env bash
# Dữ liệu tạm cho video (DB local db_gop_6_11, NV 13). Mật khẩu DB đọc từ .env hrm-api, không ghi ra đây.
# up    = vai trò tạm SIM_RICE_QUICK + cấu hình địa điểm [4,5] / người nhận [26] + tắt rice_conn_infos 1 + check-in 23:59
# reset = xoá suất hôm nay + lượt action của NV 13 (quay lại từ đầu), check-in 23:59
# down  = trả hết: xoá role, cấu hình, suất, lượt action, thông báo; bật conn 1; check-in 13:20
ENVF=/Users/dnsnamdang/Documents/DNSMEDIA/websites/ERP-HRM/HRM/hrm-api/.env
PW=$(grep -m1 '^DB_PASSWORD=' $ENVF | cut -d= -f2-); MY=$(command -v mysql || echo /opt/homebrew/opt/mysql@8.0/bin/mysql)
q(){ MYSQL_PWD="$PW" $MY -uroot -h127.0.0.1 db_gop_6_11 -N -e "$1"; }
MAXTURN=1885   # agent_turns.id lớn nhất trước khi quay (29/11 22:00)
clean_today(){
  q "DELETE h FROM rice_registration_histories h JOIN rice_registrations r ON r.id=h.rice_registration_id JOIN rice_employee_infos e ON e.id=r.rice_employee_info_id WHERE e.employee_id=13 AND r.date=CURDATE(); DELETE r FROM rice_registrations r JOIN rice_employee_infos e ON e.id=r.rice_employee_info_id WHERE e.employee_id=13 AND r.date=CURDATE(); DELETE FROM notifications WHERE created_at>=CURDATE() AND data LIKE '%rice-agent-quick%';"
  C=$(q "SELECT IFNULL(GROUP_CONCAT(DISTINCT conversation_id),'') FROM agent_turns WHERE id>$MAXTURN AND employee_id=13;")
  q "DELETE FROM agent_turns WHERE id>$MAXTURN AND employee_id=13;"
  [ -n "$C" ] && q "DELETE c FROM agent_conversations c LEFT JOIN agent_turns t ON t.conversation_id=c.id WHERE c.id IN ($C) AND t.id IS NULL;"
}
case "$1" in
reset) clean_today; q "UPDATE rice_settings SET column_value_time='23:59:00' WHERE column_name='regular_time_check_in_face_id';"; echo reset ;;
down)
  clean_today
  RID=$(q "SELECT id FROM roles WHERE company_id=1 AND base_name='SIM_RICE_QUICK';")
  [ -n "$RID" ] && q "DELETE FROM role_has_permissions WHERE role_id=$RID; DELETE FROM employee_has_roles WHERE role_id=$RID; DELETE FROM roles WHERE id=$RID;"
  q "UPDATE rice_conn_infos SET status=1 WHERE id=1; DELETE FROM rice_settings WHERE column_name IN ('agent_quick_location_ids','agent_quick_receiver_ids'); UPDATE rice_settings SET column_value_time='13:20:00' WHERE column_name='regular_time_check_in_face_id';"
  q "SELECT 'reg',COUNT(*) FROM rice_registrations r JOIN rice_employee_infos e ON e.id=r.rice_employee_info_id WHERE e.employee_id=13 AND r.date=CURDATE() UNION ALL SELECT 'role',COUNT(*) FROM roles WHERE base_name LIKE '%RICE_QUICK%' UNION ALL SELECT 'conn1',status FROM rice_conn_infos WHERE id=1 UNION ALL SELECT 'settings',COUNT(*) FROM rice_settings WHERE column_name LIKE 'agent_quick%' UNION ALL SELECT 'checkin',column_value_time FROM rice_settings WHERE column_name='regular_time_check_in_face_id' UNION ALL SELECT 'turns_new',COUNT(*) FROM agent_turns WHERE id>$MAXTURN;" ;;
q) q "$2" ;;
esac
