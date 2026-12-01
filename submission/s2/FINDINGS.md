# Section 2 findings

## 1) Matrix (n_workers = 8)

- **w1 (CPU-bound Python loop)**: `processes` nhanh nhất (2.16x), `threads` gần baseline, `async` chậm hơn.
- **w2 (checksum/C extension)**: `threads` nhanh nhất (7.46x), vượt `processes` do overhead process cao hơn lợi ích cho workload nhỏ.
- **w3 (remote-call/IO-bound)**: `threads` nhanh nhất (9.72x), `async` đứng thứ hai (7.95x), `processes` thấp hơn.

## 2) Scaling w1/processes

- `n=1 -> 3.40s`, `n=2 -> 1.91s`, `n=4 -> 1.32s`, `n=8 -> 1.29s`.
- Speed-up tăng mạnh đến `n=4`, sau đó gần bão hòa ở `n=8` (Amdahl + overhead IPC/scheduling).

## 3) Sharding correctness

- `processed_once=6000`, `duplicates=0`, `missing=0`.
- Phân phối tải 4 worker tương đối cân bằng, `imbalance=1.04x`.
- Dùng hash ổn định `blake2b` + key `(depot, route)` giúp tránh lệch tải và không phụ thuộc seed hash runtime.

## 4) Autoscaling policy

- `cpu` policy: `p95_wait=158s`, `worker_seconds=242` (rẻ tài nguyên nhưng vi phạm SLO rất nặng).
- `queue` policy: `p95_wait=11s`, `worker_seconds=1080` (tốn worker hơn nhưng giảm wait mạnh, phù hợp hệ có cold-start).
- Kết luận: queue-aware policy xử lý spike tốt hơn rõ rệt khi cold start ~20s.
