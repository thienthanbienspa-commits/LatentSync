# Thử GPU miễn phí — ZeroGPU

Workflow: **Free ZeroGPU lip-sync demo (community)**.

- Chỉ gửi cặp tệp demo công khai của ByteDance, cắt 3 giây. Không gửi video cá nhân hay dữ liệu Google Drive.
- Space [Subodh92290/latentsync-h100](https://huggingface.co/spaces/Subodh92290/latentsync-h100) là bản cộng đồng giới thiệu fine-tuned LatentSync 1.6 HD và refiner; không phải checkpoint ByteDance 1.6 nguyên bản đã được xác minh. Không dùng kết quả để kết luận chất lượng model gốc.
- Hugging Face ZeroGPU giới hạn quota theo ngày; không bảo đảm GPU luôn rảnh. Workflow xác minh token thuộc tài khoản Free cá nhân không có khả năng thanh toán và không thuộc tổ chức, không có phương án tự chuyển sang trả phí, chỉ gửi một yêu cầu, không retry tự động.
- Mã nguồn gốc và workflow **LatentSync Studio 1.6** vẫn giữ nguyên. Muốn kiểm thử checkpoint chính thức trên ZeroGPU, có thể triển khai một Space riêng của tài khoản đủ điều kiện và cần test tương thích CUDA/PyTorch; chưa triển khai Space riêng.

## Cấu hình một lần

1. Đăng nhập [Hugging Face](https://huggingface.co/), dùng tài khoản Free cá nhân, không đăng ký PRO hay thêm thanh toán.
2. Vào [Access Tokens](https://huggingface.co/settings/tokens) tạo access token quyền đọc (hoặc quyền tối thiểu cần thiết để gọi Space).
3. Vào GitHub repo **Settings → Secrets and variables → Actions → New repository secret**. Tên `HF_TOKEN`, giá trị token. Không gửi token qua chat, không commit.
4. Chạy workflow **Free ZeroGPU lip-sync demo (community)**. Nếu quota không đủ, dừng; chờ reset quota thay vì mua thêm.
5. Nếu render thành công, tải artifact `zerogpu-community-demo` và xem lại khẩu hình.

Nếu workflow báo thiếu secret, chưa có yêu cầu GPU nào được gửi. Sau khi lưu secret, rerun lượt lỗi hoặc Run workflow.
