# Kiểm tra: kỳ đánh giá năng lực có phân bổ đề thi ngẫu nhiên không — @cuong61n

## Task
- [x] 07/12 Điều tra câu hỏi "chọn được 5 đề cho 1 năng lực thì có phân bổ ngẫu nhiên không" (Redmine: chưa có số)
  - Nghiệp vụ: KHÔNG phân bổ ngẫu nhiên. 1 năng lực có thể có nhiều bộ đề (gắn ở màn Bộ đề, đối tượng = năng lực), nhưng khi lập kỳ thi, mỗi **cấp độ** của năng lực chỉ chọn **1 đề** → mọi nhân viên cùng năng lực + cùng cấp độ thi cùng 1 đề. Thứ có ngẫu nhiên là **thứ tự câu hỏi** trong đề, khi bộ đề bật "Hiển thị câu hỏi ngẫu nhiên".
  - Kỹ thuật (đã đọc code nhánh gop_db-main):
    - FE `pages/training/capacity-evaluate/components/ExamEvaluationComponent.vue:62` — `base-select2` chọn 1 (`v-model="level.exam_kit"`), không multiple.
    - BE `CapacityEvaluateService::storeEvaluationCapacityNeedLevel` — lưu 1 `exam_kit_id` / dòng `evaluation_capacity_need_levels` (năng lực × cấp độ); `storeEmployeeCapacityNeed` không lưu đề theo nhân viên; không có `inRandomOrder/shuffle/array_rand` nào ở luồng giao đề.
    - `ExamKitController::getForEvaluationCapacityTodo` — chỉ `inRandomOrder()` câu hỏi khi `show_questions_random`.
  - Trạng thái: đã trả lời, không sửa code.
