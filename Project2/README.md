# Project 2 — Tìm kiếm đa tác tử trên mê cung mở rộng

Thí nghiệm kiểm tra hai câu hỏi. Khi mê cung lớn và thức ăn thưa, dùng khoảng cách đường đi thực có giúp Pacman tìm được thức ăn không? Alpha-Beta tiết kiệm bao nhiêu lần sinh trạng thái so với Minimax?

## Chạy demo

Từ thư mục Project2, dùng Python 3 và Tk để mở cửa sổ trò chơi.

```sh
python demo_p2.py
python demo_p2.py --quiet
```

Lệnh thứ hai chạy cùng ván ở chế độ văn bản. Demo dùng mê cung 41×41, seed bản đồ 23, seed trò chơi 1. Đây là một ván thắng được chọn để minh họa (297 điểm sau 263 lượt). Bảng tổng hợp bao gồm cả các ván thua và hết lượt.

## Chạy lại thí nghiệm

```sh
python autograder.py --no-graphics
python extension_p2.py --workers 6
python probe_p2.py
```

Mốc kiểm thử là Python 3.12.16 trên Linux, mã nhóm c541743a888d. Script ghi kết quả mới vào results_p2, giữ nguyên dữ liệu tham chiếu ở ket_qua. Nếu máy ít nhân, giảm số tiến trình bằng `--workers 2`. Thử nhanh với `python extension_p2.py --games 1 --limit 10 --out quick`. Chạy nhanh chỉ kiểm tra chương trình.

## Thiết kế

- **Bản đồ.** Sao chép 9 tệp me_cung của Project1 sang layouts với tiền tố p2_. Giữ tường, Pacman và 6 chấm thức ăn. Thêm hai RandomGhost trên ô trống gần trung điểm cạnh phải và cạnh dưới. Có thể khôi phục nội dung gốc bằng cách thay hai ký tự G bằng khoảng trắng. Chương trình kiểm tra tính liên thông trước khi chạy.
- **Đối chứng.** smallClassic có 55 chấm và 2 viên năng lượng. Các bản mở rộng không có viên năng lượng. So sánh các tác tử trên cùng bản đồ để tránh gán mọi khác biệt cho kích thước.
- **Số ván.** 10 bản đồ × 5 tác tử × 3 seed trò chơi (0, 1, 2) = 150 ván. Mỗi kích thước mở rộng có 3 seed bố cục (11, 23, 37), tức 9 ván mỗi tác tử. Giới hạn 500 lượt Pacman. Hai ma chọn ngẫu nhiên đều, tách nguồn ngẫu nhiên khỏi lựa chọn khi hòa điểm của Reflex.
- **Tác tử.** Reflex đánh giá nước đi kế tiếp (ký hiệu depth 0). Minimax, Alpha-Beta và Expectimax dùng hàm better ở độ sâu 1. Một mức gồm một lượt Pacman và lượt của cả hai ma.
- **Cải tiến.** Trong mazeP2Agents.py, MazeAlphaBetaAgent kế thừa AlphaBetaAgent. Hàm q5 cộng 12/(1+d Manhattan) cho chấm gần nhất. Tác tử mới trừ phần này rồi cộng 12/(1+d BFS). BFS duyệt theo số bước hợp lệ và dừng tại chấm đầu tiên. Cách này tính được đường vòng qua tường nhưng tốn thêm thời gian. Nếu thay công thức q5, cần cập nhật phần bù tương ứng.

## Kết quả

| Bản đồ | Tác tử | Thắng | Bị bắt | Hết lượt | Ăn (%) | Điểm TB | CPU ms/lượt |
|---|---|---:|---:|---:|---:|---:|---:|
| smallClassic | Reflex | 1/3 | 2 | 0 | 93.94 | 608.67 | 0.21 |
| smallClassic | Minimax | 3/3 | 0 | 0 | 100.00 | 1286.00 | 0.86 |
| smallClassic | AlphaBeta | 3/3 | 0 | 0 | 100.00 | 1286.00 | 0.66 |
| smallClassic | Expectimax | 3/3 | 0 | 0 | 100.00 | 1286.67 | 0.95 |
| smallClassic | Alpha-Beta + BFS | 3/3 | 0 | 0 | 100.00 | 1366.00 | 0.88 |
| 41 | Reflex | 0/9 | 0 | 9 | 5.56 | -496.67 | 1.41 |
| 41 | Minimax | 0/9 | 1 | 8 | 5.56 | -529.89 | 4.30 |
| 41 | AlphaBeta | 0/9 | 1 | 8 | 5.56 | -529.89 | 4.00 |
| 41 | Expectimax | 0/9 | 1 | 8 | 5.56 | -529.89 | 4.08 |
| 41 | Alpha-Beta + BFS | 8/9 | 1 | 0 | 94.44 | 208.78 | 5.75 |
| 61 | Reflex | 0/9 | 0 | 9 | 0.00 | -500.00 | 3.88 |
| 61 | Minimax | 0/9 | 0 | 9 | 0.00 | -500.00 | 13.31 |
| 61 | AlphaBeta | 0/9 | 0 | 9 | 0.00 | -500.00 | 12.56 |
| 61 | Expectimax | 0/9 | 0 | 9 | 0.00 | -500.00 | 13.60 |
| 61 | Alpha-Beta + BFS | 9/9 | 0 | 0 | 100.00 | 221.44 | 15.53 |
| 81 | Reflex | 0/9 | 0 | 9 | 0.00 | -500.00 | 9.11 |
| 81 | Minimax | 0/9 | 0 | 9 | 0.00 | -500.00 | 29.65 |
| 81 | AlphaBeta | 0/9 | 0 | 9 | 0.00 | -500.00 | 27.00 |
| 81 | Expectimax | 0/9 | 0 | 9 | 0.00 | -500.00 | 29.31 |
| 81 | Alpha-Beta + BFS | 8/9 | 0 | 1 | 98.15 | 55.78 | 34.49 |

Trên 9 mê cung mở rộng, Alpha-Beta dùng Manhattan thắng 0/27 ván. Biến thể BFS thắng 25/27 ván. Khi thức ăn thưa, đi về phía chấm gần nhất theo tọa độ có thể dẫn tới ngõ cụt. BFS phản ánh số bước thực cần đi, kể cả khi phải tạm thời đi xa mục tiêu. Kết quả chỉ áp dụng cho các bố cục, seed và giới hạn lượt đã thử.

Alpha-Beta chọn cùng nước đi với Minimax ở 90/90 cặp đo. Ở độ sâu 1, số lần sinh trạng thái giảm từ 533 xuống 504 (5,44%). Ở độ sâu 2, số lần giảm từ 2.832 xuống 2.708 (4,38%). Tăng độ sâu không đảm bảo tỷ lệ cắt tỉa cao hơn. Hiệu quả còn phụ thuộc thứ tự xét nước đi và số nhánh tại từng trạng thái.

## Cách đọc dữ liệu

- [games.csv](ket_qua/games.csv) ghi từng ván. win là thắng, loss là bị bắt, limit là chưa kết thúc sau 500 lượt. Điểm ván hết lượt được ghi tại thời điểm dừng. Tỷ lệ thắng chia cho tất cả ván, gồm cả limit. trace là SHA256 của chuỗi hành động Pacman.
- [summary.csv](ket_qua/summary.csv) tổng hợp theo kích thước và tác tử. eaten_pct là phần trăm thức ăn đã ăn. calls_turn là số lần gọi generateSuccessor trong getAction chia số lượt. cpu_ms_turn đo mili giây CPU mỗi quyết định bằng process_time_ns, gồm chi phí bộ đếm. Mỗi ván có trọng số bằng nhau. Thời gian phụ thuộc máy.
- [probe.csv](ket_qua/probe.csv) đo riêng trên 9 bản đồ mở rộng. Lấy trạng thái trước các lượt 0, 5, 10, 15, 20 của Expectimax độ sâu 1, seed 42. Đánh giá 3 thuật toán ở 2 độ sâu trên cùng 45 mẫu. Các mẫu có thể lặp lại khi tác tử đi vòng. Mức giảm = 100 × (1 − tổng calls Alpha-Beta / tổng calls Minimax).

Mã nền và bài tập được phát triển bởi [UC Berkeley CS188](https://ai.berkeley.edu/). Giữ nguyên thông tin tác giả và điều kiện sử dụng trong các tệp gốc.
