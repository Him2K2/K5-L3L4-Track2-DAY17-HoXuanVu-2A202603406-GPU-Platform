# GPU/ML stack (S1 trên Colab)

1. **Hardware**: Tesla T4 (15360 MiB), capability `[7,5]`
2. **Driver**: `580.82.07`
3. **CUDA runtime**: `13.0`
4. **cuDNN**: `92800`
5. **PyTorch**: `2.14.1+cu130` trên Python `3.13.16` (Linux 6.6.159+)
6. **Lab code**: `lab/s1/pipeline.py` + benchmark harness

## Câu hỏi bắt buộc

### 1) Wheel PyTorch build cho CUDA mới hơn mức driver hỗ trợ sẽ lỗi gì?

Thường lỗi ở tầng runtime CUDA khi khởi tạo context hoặc load kernel (ví dụ không tương thích driver/runtime), dẫn tới torch không dùng được GPU dù code Python đúng.

### 2) Image chỉ build cho `sm_90` chạy trên GPU khác kiến trúc sẽ ra sao?

Kernel đã build sẵn cho `sm_90` có thể không chạy được trên GPU compute capability thấp hơn (ví dụ T4/1650Ti), gây lỗi không có kernel image phù hợp cho thiết bị.
