# Chapter 7 — AI Refactoring and Code Review

Member 2 phụ trách review API cảnh báo và các hàm đo EAR, MAR, PERCLOS của SleepAlert. Bắt đầu từ mã nguồn tại commit `e2b8357`.

1. Dùng [prompt review](prompts/review-and-refactor.prompt.md) với mã thật và đặc tả Chương 3.
2. Kiểm chứng phát hiện bằng dòng code, đầu vào tái hiện và hành vi mong đợi. Xem [biên bản review](docs/code-review.md).
3. Tách trách nhiệm lưu cảnh báo khỏi route và kiểm tra hồi quy. Khi PR Chương 6 sẵn sàng, review riêng phần tích hợp của Member 1.

Điều kiện bàn giao là các trường hợp API hợp lệ giữ mã phản hồi và dữ liệu như cũ. Giới hạn danh sách nhỏ hơn 1 có hành vi mới được ghi trong tài liệu API.
