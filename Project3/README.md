# Project 3 — Reinforcement Learning

## Chạy Gridworld

Từ thư mục gốc repository, vào `Project3` rồi chạy Value Iteration trên BridgeGrid bằng giao diện ký tự.

```sh
cd Project3
python3 -B gridworld.py -a value -i 100 -g BridgeGrid -d 0.9 -n 0.0 -t -q
```

- `-a` chọn agent: `value` là Value Iteration, `priosweepvalue` là Prioritized Sweeping, `q` là Q-Learning.
- `-i` là số vòng cập nhật Value Iteration; `-k` là số episode mô phỏng cho Gridworld.
- `-g` chọn bài toán: `BookGrid`, `BridgeGrid`, `CliffGrid`, `DiscountGrid` hoặc `MazeGrid`.
- `-d` đặt discount factor; `-n` đặt xác suất hành động đi lệch hướng; `-r` đặt living reward.
- `-t` dùng giao diện văn bản; `-q` bỏ phần hiển thị từng bước của các episode.

So sánh chính sách trên BridgeGrid khi hành động chắc chắn và khi có nhiễu.

```sh
python3 -B gridworld.py -a value -i 100 -g BridgeGrid -d 0.9 -n 0.0 -t -q
python3 -B gridworld.py -a value -i 100 -g BridgeGrid -d 0.9 -n 0.2 -t -q
python3 -B gridworld.py -a priosweepvalue -i 100 -g BridgeGrid -d 0.9 -n 0.2 -t -q
```

Với `noise=0.0`, agent có thể chọn đi qua cầu; khi `noise=0.2`, khả năng trượt sang ô bên cạnh làm thay đổi giá trị và chính sách. Prioritized Sweeping dùng cùng MDP nhưng cập nhật trạng thái theo độ ưu tiên.

## Chạy Q-Learning

Chạy Q-Learning trên BridgeGrid trong 100 episode, dùng giao diện văn bản và bỏ hiển thị từng bước.

```sh
python3 -B gridworld.py -a q -k 100 -g BridgeGrid -d 0.9 -n 0.2 -l 0.5 -e 0.1 -t -q
```

- `-k` đặt số episode; `-l` là learning rate (`alpha`); `-e` là xác suất exploration (`epsilon`).
- Q-Learning học từ các chuyển trạng thái và phần thưởng quan sát được, không cần truy cập trực tiếp xác suất chuyển trạng thái của MDP.

## Chạy Pacman với Q-Learning

Project3 cũng chạy các agent học tăng cường trong Pacman. Lệnh sau huấn luyện PacmanQAgent trong 2.000 episode rồi kiểm tra thêm 100 ván trên `smallGrid`.

```sh
python3 -B pacman.py -p PacmanQAgent -x 2000 -n 2100 -l smallGrid -q -f
```

- `-p` chọn agent; dùng `PacmanQAgent` cho Q-Learning dạng bảng hoặc `ApproximateQAgent` cho xấp xỉ tuyến tính.
- `-x` là số episode huấn luyện; `-n` là tổng số ván, bao gồm cả huấn luyện và kiểm tra.
- `-q` tắt hiển thị; `-f` cố định seed ngẫu nhiên để kết quả có thể lặp lại.
- Sau số episode huấn luyện, lớp `ReinforcementAgent` đặt `epsilon` và `alpha` về 0 để chạy các episode kiểm tra mà không exploration hoặc học tiếp.

Chạy Approximate Q-Learning với `SimpleExtractor` trên `mediumClassic`.

```sh
python3 -B pacman.py -p ApproximateQAgent -a extractor=SimpleExtractor -x 50 -n 60 -l mediumClassic -q -f
```

`IdentityExtractor` biểu diễn mỗi cặp (state, action) bằng một đặc trưng riêng; `SimpleExtractor` tạo các đặc trưng như bias, ăn thức ăn, thức ăn gần nhất và ghost ở cách một bước. Agent xấp xỉ Q-value bằng tổng có trọng số của các đặc trưng.

## Chạy phân tích và autograder

In các bộ tham số trả lời câu hỏi phân tích MDP.

```sh
python3 -B analysis.py
```

Các hàm `question2`, `question3a`–`question3e` chọn discount, noise và living reward để tạo các chính sách yêu cầu. `question7` trả về `NOT POSSIBLE` theo kết quả phân tích của bài.

Chạy bộ kiểm thử đầy đủ từ thư mục `Project3`.

```sh
python3 -B autograder.py
```

Autograder kiểm tra các câu hỏi q1–q9: Value Iteration, lựa chọn tham số cho Gridworld, Prioritized Sweeping, Q-Learning, lựa chọn hành động epsilon-greedy, phân tích câu hỏi, Pacman Q-Learning và Approximate Q-Learning. Lệnh trên chạy toàn bộ test; có thể dùng `-q q8` để chỉ chạy câu q8.

## Đọc chương trình theo thứ tự

1. `mdp.py` định nghĩa giao diện MDP: states, actions, transition probabilities, rewards và terminal states.
2. `gridworld.py` cài đặt môi trường lưới; `environment.py` định nghĩa giao diện môi trường tương tác. `crawler.py` và `pacman.py` cung cấp các môi trường học khác.
3. `valueIterationAgents.py` cài Value Iteration và Prioritized Sweeping. Value Iteration lưu bản sao giá trị trước mỗi vòng để cập nhật đồng bộ; Prioritized Sweeping lập tập predecessor và ưu tiên trạng thái có sai số Bellman lớn hơn `theta`.
4. `learningAgents.py` quản lý episode, reward, epsilon, alpha và discount. `qlearningAgents.py` cài Q-Learning, PacmanQAgent và ApproximateQAgent.
5. `featureExtractors.py` định nghĩa `IdentityExtractor`, `CoordinateExtractor` và `SimpleExtractor`; `analysis.py` lưu câu trả lời cho các câu hỏi tham số.
6. `test_cases/` và `reinforcementTestClasses.py` chứa cấu hình cùng lớp kiểm thử được `autograder.py` sử dụng.

## Đọc kết quả

| Nội dung đầu ra | Ý nghĩa |
|---|---|
| `V(s)` / Values | Giá trị kỳ vọng dài hạn của trạng thái sau các vòng cập nhật. |
| `Q(s,a)` / Q-Values | Giá trị kỳ vọng khi chọn hành động `a` tại trạng thái `s`. |
| Policy | Hành động có Q-value lớn nhất; trạng thái không có hành động hợp lệ trả về `None`. |
| Reward / Average Rewards | Phần thưởng trong episode và trung bình reward trong quá trình huấn luyện/kiểm tra. |
| `epsilon` | Xác suất chọn ngẫu nhiên một hành động để exploration. |
| `alpha` | Tốc độ cập nhật Q-value hoặc trọng số đặc trưng. |
| `gamma` | Hệ số discount phần thưởng tương lai. |
| Điểm autograder | Kết quả kiểm thử cục bộ; không phải điểm đã đăng ký trên hệ thống môn học. |

Trong lần chạy autograder hiện có của repository, toàn bộ q1–q9 đều qua; tổng provisional là `26/25` do câu q4 có điểm thưởng. Kịch bản huấn luyện chuẩn của q8 chạy 2.000 episode và kiểm tra 100 episode trên `smallGrid`, đạt 100/100 ván thắng với điểm trung bình 500,68. Kết quả huấn luyện có thể thay đổi nếu không cố định seed hoặc thay đổi tham số/môi trường.

## Bài mở rộng

Thí nghiệm Gridworld stochastic 31 × 31 so sánh Value Iteration, Prioritized Sweeping và Q-Learning nằm trong [`Extend/`](Extend/). Xem [README thí nghiệm](Extend/README.md), [báo cáo mở rộng](Extend/report.docx) hoặc [bản Markdown](Extend/report.md).
