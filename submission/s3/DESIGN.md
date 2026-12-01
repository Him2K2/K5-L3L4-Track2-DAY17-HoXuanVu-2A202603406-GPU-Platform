# Retail receipt OCR service design

## 1) Ứng dụng và tải
- Ứng dụng OCR hóa đơn cho chuỗi bán lẻ, trả JSON cho ERP.
- Peak tải: 120 RPS, hệ số peak/avg ~3, SLO p95 250ms.

## 2) Nút thắt và bằng chứng
- Từ S2: `queue` policy có p95 wait 11s, thấp hơn rất nhiều so với `cpu` policy 158s.
- Kết luận: với cold-start đáng kể, tín hiệu queue phản ánh nghẽn tốt hơn CPU%.

## 3) Sizing
- Tier `api-gateway`: 3 replicas ở peak theo công thức `ceil(λ/(X·ρ))`.
- Tier `ocr-inference`: 4 replicas GPU ở peak theo cùng công thức.
- In-flight theo Little’s law `L = λW` khớp với `design.yaml`.

## 4) Kiến trúc
Client -> API Gateway -> Queue -> GPU Inference -> Result Store/ERP callback.

## 5) GPU
- Loại GPU: T4 (mỗi replica inference 1 GPU).
- Chia sẻ: time-slicing cho môi trường tiết kiệm chi phí.

## 6) Manifest
- `manifests/inference-deployment.yaml`
- `manifests/inference-service.yaml`
- `manifests/inference-hpa.yaml`

## 7) Khi hệ thống hỏng
- Burst queue + cold-start.
- GPU OOM.
- GPU node lỗi/driver mismatch.

## 8) Chi phí và phương án rẻ hơn
- Thiết kế hiện tại ưu tiên SLO nên cost cao hơn chế độ tiết kiệm.
- Phương án rẻ hơn: pre-warm ít hơn ngoài giờ cao điểm, scale sâu theo queue và route traffic không ưu tiên sang batch/offline.
