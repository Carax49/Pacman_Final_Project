# Báo cáo mở rộng Project 3: Lập kế hoạch và học trên Gridworld 31 × 31

**Chủ đề:** Reinforcement Learning — Value Iteration, Prioritized Sweeping và Q-Learning  
**Ngày thực hiện:** 13/12/2026  
**Môi trường đo:** Python 3.14.7, chạy cục bộ trong repository

## 1. Mục tiêu

Mở rộng các bài Gridworld nhỏ trong Project 3 thành một MDP dạng lưới có nhiều trạng thái, tường, chuyển động không chắc chắn, phần thưởng sống âm và nhiều trạng thái kết thúc. Trên cùng kịch bản, so sánh hai thuật toán lập kế hoạch có mô hình là Value Iteration và Prioritized Sweeping; đồng thời đánh giá Q-Learning, thuật toán model-free đã học trong project.

## 2. Mô hình kịch bản

| Tham số | Thiết lập |
|---|---:|
| Kích thước | 31 × 31 ô |
| Seed sinh bản đồ | 2026 |
| Trạng thái hợp lệ | 682 |
| Tường bên trong | 159/841 = 18,9% |
| Start | (1, 1) |
| Goal | (29, 29), reward +100 |
| Hazards | (16, 8), (18, 10), (24, 1), reward −40 |
| Reward mỗi bước thường | −1 |
| Discount factor | γ = 0,97 |
| Stochasticity | 85% đi đúng hướng, 7,5% cho mỗi hướng vuông góc |

Các ô tường không thể đi qua; nếu hành động hoặc cú trượt dẫn vào tường, agent giữ nguyên vị trí. Đích và hazard là trạng thái hấp thụ, không có action tiếp theo. Mê cung được sinh ngẫu nhiên bằng seed cố định; các vùng mở không liên thông với điểm đầu được chuyển thành tường để tránh trạng thái thừa không thể tới.

![Sơ đồ mê cung và vị trí start, goal, hazard](visualizations/scenario_map.png)

*Hình 1. Bản đồ 31 × 31; màu tối là tường, ba ô đỏ là hazard.*

## 3. Phương pháp và độ đo

### Value Iteration

Dùng implementation trong `Project3/valueIterationAgents.py` với 250 sweep cập nhật đồng bộ. Độ chính xác được đo bằng Bellman residual tối đa:

`max_s |V(s) − max_a Σ_s' P(s'|s,a)[R(s,a,s') + γV(s')]|`.

### Prioritized Sweeping

Dùng implementation hiện có với tối đa 12.000 lần pop khỏi priority queue và θ = 10⁻⁵. Thuật toán lập predecessor trước, sau đó ưu tiên cập nhật các trạng thái có sai số Bellman lớn. Số pop là ngân sách tối đa; thuật toán có thể dừng sớm nếu hàng đợi rỗng.

### Q-Learning

Dùng `QLearningAgent` hiện có, không cung cấp mô hình chuyển trạng thái cho agent. Huấn luyện 8.000 episode, mỗi episode tối đa 350 bước; α = 0,18, γ = 0,97, ε bắt đầu 0,30 và giảm theo episode đến tối thiểu 0,03.

Sau khi lập kế hoạch/huấn luyện, mỗi policy được đánh giá trên 300 rollout dùng cùng bộ seed lấy mẫu và giới hạn 350 bước. Độ đo báo cáo gồm thời gian chạy, số lần truy vấn transition của planner hoặc số transition trải nghiệm của Q-Learning, Bellman residual, giá trị trạng thái đầu, reward chiết khấu trung bình, tỷ lệ tới đích, tỷ lệ vào hazard và số bước trung bình.

## 4. Kết quả

| Thuật toán | Ngân sách | Runtime | Model query / train step | Residual | V(start) | Return TB | Success | Hazard | Số bước TB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Value Iteration | 250 sweep | 1.530 s | 678.000 query | 0,000493 | −15,206945 | −15,2798 | 100% | 0% | 67,04 |
| Prioritized Sweeping | ≤12.000 pop | 2.010 s | 231.964 query | 0,079982 | −15,527964 | −15,3708 | 100% | 0% | 67,22 |
| Q-Learning | 8.000 episode | 4.353 s | 834.805 train step | n/a | −15,719128 | −16,5555 | 100% | 0% | 69,49 |

Trong lúc huấn luyện, Q-Learning tới đích ở 90,43% episode; 1,96% episode kết thúc tại hazard và 7,61% chạm giới hạn 350 bước. Khi ε được đặt về 0 và policy được đánh giá greedy, agent tới đích trong cả 300 rollout và không gặp hazard.

![So sánh runtime và số thao tác](visualizations/runtime_effort.png)

*Hình 2. Runtime lập kế hoạch/huấn luyện và số thao tác. Q-Learning dùng transition trải nghiệm; VI/PS truy vấn mô hình.*

![So sánh chất lượng policy](visualizations/policy_quality.png)

*Hình 3. Reward chiết khấu, số bước và tỷ lệ tới đích trên cùng 300 rollout.*

## 5. Phân tích

1. **Số lần truy vấn mô hình:** Prioritized Sweeping dùng 231.964 truy vấn transition, ít hơn 678.000 của Value Iteration khoảng 65,8%.
2. **Thời gian thực thi:** dù giảm số truy vấn mô hình, Prioritized Sweeping mất 2,010 giây, cao hơn 1,530 giây của Value Iteration khoảng 31,4%. Mã `util.PriorityQueue.update` tìm phần tử bằng quét danh sách rồi dựng lại heap; chi phí thao tác hàng đợi có thể lấn át số backup tiết kiệm được.
3. **Độ hội tụ và chất lượng policy:** Value Iteration đạt residual 0,000493, thấp hơn đáng kể residual 0,079982 của Prioritized Sweeping trong ngân sách hiện tại. Tuy nhiên, success rate của hai policy đều 100%, tỷ lệ hazard 0%, và số bước trung bình chỉ lệch khoảng 0,18 bước trong 300 rollout.
4. **Model-free và model-based:** Q-Learning không cần truy vấn transition model nhưng cần 834.805 trải nghiệm và khoảng 4,353 giây huấn luyện để có policy đạt 100% success ở rollout greedy. Runtime này bao gồm huấn luyện; không thể so trực tiếp như cùng một loại công việc với runtime lập kế hoạch của Value Iteration/Prioritized Sweeping.

## 6. Kết luận

Kịch bản 31 × 31 tạo không gian trạng thái lớn hơn rõ rệt so với grid nhỏ của bài thực hành, đồng thời kết hợp chướng ngại vật, ba trạng thái nguy hiểm và chuyển động ngẫu nhiên. Trong phép đo này, Value Iteration cho residual tốt nhất và thời gian thấp nhất. Prioritized Sweeping giảm đáng kể số truy vấn transition nhưng chưa nhanh hơn do overhead của priority queue và ngân sách cập nhật hữu hạn. Q-Learning đạt policy tốt sau huấn luyện tương đối ngắn trên môi trường đã dựng, nhưng cần nhiều tương tác hơn và cho return trung bình thấp hơn đôi chút.

Kết quả mô tả đúng một cấu hình, một seed bản đồ và 300 rollout đánh giá. Runtime có thể thay đổi giữa các máy; nên tăng số seed/rollout khi cần kết luận thống kê rộng hơn.

## 7. Tái lập

```sh
cd Project3/Extend
python -B run_experiment.py
```

Script sinh lại bản đồ/cấu hình và ghi `results.csv`. Các tham số thí nghiệm được khai báo ở đầu `run_experiment.py`; seed bản đồ hiện là 2026.
