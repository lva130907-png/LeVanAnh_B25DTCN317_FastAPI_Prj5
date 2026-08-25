# Checklist test API — Research Group Management
# Dùng trên Swagger: http://localhost:8000/docs
# Hoặc Postman. Mỗi dòng: làm xong thì đánh [x]

Cách lấy token (làm trước khi test API có ổ khóa):
1. POST /auth/register
2. POST /auth/login → copy access_token
3. Swagger: nút Authorize → dán token → Authorize
4. Postman: header Authorization = Bearer <token>

Không được 500 ở các case dưới. Đúng thì ra 200/201 hoặc 400/401/403/404.

---

## A. Health
- [ ] GET /health → 200, { "status": "ok" }

## B. Auth (không cần token)

Đúng:
- [ ] POST /auth/register email mới → 201, có id, không có password_hash
- [ ] POST /auth/login đúng email/password → 200, có access_token

Sai:
- [ ] Register trùng email → 400
- [ ] Register thiếu field → 400 (không phải 422/500)
- [ ] Login sai mật khẩu → 401
- [ ] Login email không tồn tại → 401

## C. Users (cần JWT)

Đúng:
- [ ] GET /users/me với token → 200, đúng user, không có password_hash
- [ ] GET /users với user role ADMIN → 200 (đổi role trong MySQL nếu cần)

Sai:
- [ ] GET /users/me không gửi token → 401
- [ ] GET /users/me token bậy → 401
- [ ] GET /users bằng USER thường → 403

## D. Đề tài (cần JWT)

Đúng:
- [ ] POST /research-projects { "name": "De tai A" } → 201, mình là owner
- [ ] GET /research-projects → 200, thấy đề tài vừa tạo
- [ ] GET /research-projects?name=A → 200, lọc theo tên
- [ ] GET /research-projects/{id} (mình là member) → 200
- [ ] PATCH /research-projects/{id} { "name": "Ten moi" } (OWNER) → 200
- [ ] DELETE /research-projects/{id} (OWNER) → 200

Sai:
- [ ] POST name rỗng hoặc toàn space → 400
- [ ] GET /research-projects/99999 → 404
- [ ] User khác (không phải member) GET chi tiết → 403
- [ ] MEMBER (không phải owner) PATCH/DELETE đề tài → 403

## E. Thành viên

Chuẩn bị: User1 = owner, User2 = user khác đã register, lấy id User2.

Đúng:
- [ ] POST /research-projects/{id}/members { "user_id": id_user2 } (OWNER) → 201
- [ ] GET /research-projects/{id}/members → 200, có OWNER + MEMBER
- [ ] DELETE /research-projects/{id}/members/{id_user2} (OWNER) → 200

Sai:
- [ ] Thêm member trùng → 400
- [ ] Thêm user_id không tồn tại → 404
- [ ] MEMBER thêm member → 403
- [ ] Xóa OWNER cuối cùng → 400

## F. Nhiệm vụ

Đúng:
- [ ] POST /research-projects/{id}/research-tasks { "title": "Task 1", "priority": "HIGH" } → 201, status TODO
- [ ] POST có assignee_id = member của đề tài → 201
- [ ] GET /research-projects/{id}/research-tasks → 200, có total, skip, limit, items
- [ ] GET .../research-tasks?status=TODO&priority=HIGH&title=Task → 200, lọc đúng
- [ ] GET .../research-tasks?skip=0&limit=1&sort_by=created_at → 200
- [ ] GET /research-tasks/{task_id} (member) → 200
- [ ] PATCH /research-tasks/{task_id} OWNER đổi title → 200
- [ ] PATCH assignee chỉ { "status": "DONE" } → 200
- [ ] DELETE /research-tasks/{task_id} OWNER → 200

Sai:
- [ ] Tạo task title rỗng → 400
- [ ] status = ABC → 400
- [ ] priority = ABC → 400
- [ ] assignee_id không phải member đề tài → 400
- [ ] GET task của đề tài mình không tham gia → 403
- [ ] GET /research-tasks/99999 → 404
- [ ] MEMBER thường PATCH task không phải mình được giao → 403
- [ ] Assignee PATCH { "title": "hack" } → 403
- [ ] MEMBER DELETE task → 403
- [ ] List task đề tài A không chứa task đề tài B

## G. Không được 500
- [ ] Tất cả case trên không ra Internal Server Error
- [ ] JSON lỗi luôn dạng { "success": false, "message": "..." }

## H. Swagger dễ đọc
- [ ] /docs có nhóm: Health, Auth, Users, Research Projects, Research Tasks
- [ ] Mỗi API có summary + mô tả
- [ ] Có hiện 400/401/403/404
- [ ] Có nút Authorize
