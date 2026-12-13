# Project 3 — Mở rộng: Gridworld ngẫu nhiên 31 × 31

## Mục tiêu

So sánh ba kỹ thuật học trong Project 3 trên một MDP lớn hơn Gridworld mẫu: Value Iteration, Prioritized Sweeping và Q-Learning. Kịch bản có mê cung sinh theo seed cố định, 682 trạng thái đi được, 159 ô tường bên trong, một đích, ba ô nguy hiểm và xác suất trượt khi di chuyển.

## Chạy thí nghiệm

Từ thư mục gốc repository:

```sh
cd Project3/Extend
python -B run_experiment.py
```

Script dùng lại `ValueIterationAgent`, `PrioritizedSweepingValueIterationAgent` và `QLearningAgent` trong `Project3`. Nó ghi cấu hình vào [`scenario_config.json`](scenario_config.json), bản đồ ký tự vào [`scenario_31x31.txt`](scenario_31x31.txt), và số đo mới vào [`results.csv`](results.csv). Chạy lại sẽ ghi đè các kết quả này.

## Kịch bản

| Thuộc tính | Giá trị |
|---|---:|
| Kích thước ma trận | 31 × 31 |
| Seed sinh bản đồ | 2026 |
| Trạng thái đi được | 682 |
| Tường bên trong | 159 / 841 ô (18,9%) |
| Điểm đầu / đích | (1, 1) / (29, 29) |
| Ô nguy hiểm | 3 ô hấp thụ, phần thưởng −40 |
| Phần thưởng bước / đích | −1 / +100 |
| Trượt hành động | 15%; 85% đi đúng hướng, 7,5% mỗi hướng vuông góc |
| Discount | 0,97 |

Tường biên bao quanh bản đồ. Bộ sinh loại bỏ các ô mở không liên thông với điểm xuất phát để mọi trạng thái trong MDP đều có thể tới được. Khi đi vào đích hoặc ô nguy hiểm, episode kết thúc.

## Thiết lập thuật toán và phép đo

| Thuật toán | Ngân sách chạy | Đo lường chính |
|---|---|---|
| Value Iteration | 250 vòng cập nhật đồng bộ | Thời gian, số lần truy vấn transition, Bellman residual, giá trị start và rollout |
| Prioritized Sweeping | Tối đa 12.000 lần lấy trạng thái khỏi priority queue; θ = 10⁻⁵ | Cùng các phép đo với Value Iteration |
| Q-Learning | 8.000 episode, tối đa 350 bước/episode; α = 0,18; ε giảm từ 0,30 xuống sàn 0,03 | Thời gian huấn luyện, số transition đã trải nghiệm và rollout |

Mỗi policy được đánh giá trên cùng 300 rollout với seed lấy mẫu cố định và giới hạn 350 bước. Các chỉ số gồm reward chiết khấu trung bình, tỷ lệ tới đích, tỷ lệ kết thúc ở ô nguy hiểm, số bước trung bình và residual tối ưu Bellman (áp dụng cho hai thuật toán có mô hình). Q-Learning là model-free nên residual được ghi `n/a`.

## Trực quan hóa

![Bản đồ Gridworld 31 × 31](visualizations/scenario_map.png)

![Thời gian và số thao tác](visualizations/runtime_effort.png)

![Chất lượng policy](visualizations/policy_quality.png)

Tạo lại các hình sau khi cập nhật CSV hoặc bản đồ:

```sh
python -B plot_results.py
python -B build_report.py
```

Lệnh đầu tạo lại ba hình PNG từ CSV và bản đồ; lệnh thứ hai dựng lại `report.docx` từ `report.md` và nhúng các hình vào tài liệu.

## Kết quả đã đo

| Thuật toán | Thời gian | Transition query / bước train | Bellman residual | Return TB | Tới đích | Vào nguy hiểm | Bước TB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Value Iteration | 1,530 s | 678.000 query | 0,000493 | −15,2798 | 100% | 0% | 67,04 |
| Prioritized Sweeping | 2,010 s | 231.964 query | 0,079982 | −15,3708 | 100% | 0% | 67,22 |
| Q-Learning | 4,353 s | 834.805 transition train | n/a | −16,5555 | 100% | 0% | 69,49 |

Q-Learning đạt đích trong 90,43% episode huấn luyện; 1,96% kết thúc ở hazard và 7,61% chạm giới hạn bước. Cả 300 rollout greedy sau huấn luyện đều tới đích. Các số đo đầy đủ, bao gồm giá trị trạng thái đầu và cấu hình, có trong CSV/JSON.

## Nhận xét

- Trong ngân sách đã chọn, Prioritized Sweeping giảm khoảng 65,8% số truy vấn transition của bộ lập kế hoạch so với Value Iteration, nhưng thời gian chạy đo được cao hơn khoảng 31,4%. Priority queue hiện tại cập nhật phần tử bằng cách quét danh sách và heapify, nên ít truy vấn mô hình hơn chưa đồng nghĩa với thời gian thấp hơn.
- Residual của Value Iteration nhỏ hơn residual của Prioritized Sweeping ở ngân sách tương ứng. Tuy vậy, hai policy cho tỷ lệ thành công và số bước gần như bằng nhau trong 300 rollout.
- Q-Learning không truy vấn mô hình chuyển trạng thái để lập kế hoạch, nhưng cần 834.805 trải nghiệm trong quá trình huấn luyện. Sau huấn luyện, policy đạt tỷ lệ tới đích 100% trên tập rollout đánh giá.
- Thời gian là số đo của một lần chạy trên máy cục bộ và có thể đổi theo phần cứng, phiên bản Python và tải hệ thống. Đây là benchmark thực nghiệm, không phải bảo đảm thời gian trên máy khác.

## Đọc mã theo thứ tự

1. `scenario_config.json` và `scenario_31x31.txt`: thông số và bản đồ được sinh.
2. `run_experiment.py`: định nghĩa MDP, sinh chuyển trạng thái, huấn luyện/evaluate agent và ghi CSV.
3. `../valueIterationAgents.py`: Value Iteration và Prioritized Sweeping.
4. `../qlearningAgents.py`: Q-Learning dạng bảng.
5. [`report.md`](report.md) / [`report.docx`](report.docx): báo cáo kết quả mở rộng.
