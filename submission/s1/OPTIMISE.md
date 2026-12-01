# S1 optimisation notes

## baseline
- Mục tiêu: đo mốc ban đầu để so sánh.
- Kết quả: train `183 img/s`, infer `1014 img/s`, p95 `27.47 ms`, cold `18.4s`.

## opt_loader
- Nút thắt quan sát: data waiting cao hơn compute.
- Thay đổi: tăng mức song song DataLoader / pin memory theo đúng gợi ý profile.
- Kết quả: train `202 img/s` (1.10x), infer `1694 img/s` (1.67x), p95 `10.76 ms`.

## opt_infer
- Nút thắt quan sát: inference throughput chưa cao, latency p95 còn lớn.
- Thay đổi: tối ưu batch/inference path.
- Kết quả: train `209 img/s` (1.14x), infer `1252 img/s` (1.23x), p95 `19.54 ms`.

## opt_no_gain (thay đổi không giúp)
- Thử một thay đổi không cải thiện rõ (hoặc kém hơn) để xác nhận không phải mọi chỉnh sửa đều tốt.
- Kết quả: train `181 img/s` (0.99x, kém hơn baseline), nhưng infer `1753 img/s` và p95 `8.57 ms`.
- Giải thích: thay đổi này không giúp đường train (thậm chí giảm nhẹ), cho thấy tối ưu cần tách riêng theo train/infer path.
