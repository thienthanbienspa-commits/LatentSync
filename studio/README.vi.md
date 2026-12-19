# VAN HI LatentSync Studio 1.6

Tiện ích bổ sung cho [LatentSync của ByteDance](https://github.com/bytedance/LatentSync). Giữ nguyên mã nguồn upstream, giấy phép Apache-2.0 của mã nguồn và attribution. Checkpoint tải từ Hugging Face khi chạy; không đưa checkpoint vào Git.

## Bắt đầu

1. Vào **Actions**, bật workflows nếu GitHub yêu cầu vì đây là fork public.
2. Workflow **LatentSync Studio 1.6** tự chạy test CPU khi cập nhật file Studio. Test kiểm tra FFmpeg, tách tiếng 16 kHz/mono, video 25 FPS và từ chối video không có âm thanh. Test này không dựng chuyển động môi. Có thể bấm **Run workflow**, chọn mode `test` (mặc định) để kiểm tra thủ công mà không sử dụng GPU.
3. Muốn render thật: cần Linux NVIDIA GPU được cấp quyền, tối thiểu 18 GB VRAM (khuyến nghị 24 GB hoặc cao hơn), đủ dung lượng trống và CUDA tương thích PyTorch. Runner GitHub tiêu chuẩn không có GPU.
4. Cấu hình **Settings → Secrets and variables → Actions → Variables → New repository variable**, tên `LATENTSYNC_GPU_RUNNER`, giá trị là tên/label của Linux GPU runner đã được cấp quyền và xác nhận chi phí. Không sử dụng self-hosted runner tồn tại lâu hoặc chứa dữ liệu nhạy cảm cho repo public; nên chạy trên runner cô lập dùng một lần, hoặc chuyển phần execution sang repo private.
5. **Actions → LatentSync Studio 1.6 → Run workflow**. Chọn mode `render`, source `demo`, 15 giây, 20 steps. Khi thành công, tải artifact **latentsync-1.6-demo** để đánh giá. Workflow không tự đặt GPU hay phát sinh chi phí GPU khi chưa cấu hình runner và chưa bấm chạy.
6. Bản đầu giới hạn 30 giây để dễ đo thời gian/chất lượng; các video dài cần chia đoạn và kiểm tra nối cảnh trước khi mở giới hạn.

## Chỉ gửi một video từ Google Drive

- Tạo remote rclone tên `gdrive` bằng tài khoản Drive của anh và khóa quyền truy cập đúng thư mục cần dùng.
- Lưu cấu hình remote dưới dạng secret Actions `RCLONE_CONFIG_BASE64` (base64 của file rclone.conf; không commit, không dán vào issue hay chat; coi như mật khẩu).
- Đưa một MP4 có âm thanh vào `LatentSync/input.mp4` trong Drive đã cấu hình.
- Run workflow với mode `render`, source `drive`, xác nhận quyền sử dụng video của người xuất hiện trong phim. Kết quả ở `LatentSync/output/lipsync-<run-id>.mp4` trên Drive, không upload artifact công khai. Không cung cấp link video riêng tư trong workflow inputs/logs.
- Có thể dùng tài liệu [rclone Google Drive](https://rclone.org/drive/) để thiết lập remote.

## Tham số và kiểm thử

Upstream uses `configs/unet/stage2_512.yaml`, `ByteDance/LatentSync-1.6`, mặc định 20 steps và guidance 1.5. Tệp `studio/prepare.py` nhận video chứa audio; mẫu demo upstream có WAV riêng. Output được kiểm tra có video, audio và thời lượng phù hợp. Đây **không phải** đánh giá trực quan/điểm lip-sync; cần xem kết quả đầu tiên trước khi tăng quy mô.

Không sử dụng workflow cho video của người không đồng ý hoặc để lừa dối. Mã nguồn Apache-2.0 không đồng nghĩa mọi checkpoint/dependency có cùng điều khoản. Tại thời điểm triển khai, quyền thương mại của chính checkpoint 1.6 cần xác minh riêng: [upstream issue #369](https://github.com/bytedance/LatentSync/issues/369). Chỉ dùng thử nghiệm với media được phép.

## Chạy thử GPU miễn phí

[Xem hướng dẫn ZeroGPU cộng đồng (chỉ video mẫu công khai)](ZEROGPU.vi.md). Đây là đường thử bổ sung; không thay thế checkpoint ByteDance chính thức.
