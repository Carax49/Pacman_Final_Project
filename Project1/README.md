# Project 1 — Pac-Man Search

## Chạy mê cung mở rộng

Từ thư mục gốc Pac-Man, vào `Project1` rồi chạy Pac-Man với agent tìm chấm gần nhất của Q8.

```sh
cd Project1
python3 -B pacman.py -l me_cung_41_seed_11 -p ClosestDotSearchAgent
```

- `-l` chọn bản đồ trong [`layouts/`](layouts/). Nhập tên bản đồ, có thể bỏ đuôi `.lay`.
- `-p` chọn agent điều khiển Pac-Man. `ClosestDotSearchAgent` (Q8) lặp BFS tới chấm gần nhất. `AStarFoodSearchAgent` (Q7) lập đường để ăn hết thức ăn bằng A*.
- Thêm `-t --frameTime 0` để xem bằng ký tự trong terminal và bỏ thời gian chờ giữa các bước. Dùng `-q` nếu chỉ cần kết quả cuối.

So hai agent trên cùng bản đồ.

```sh
python3 -B pacman.py -q -l me_cung_41_seed_11 -p ClosestDotSearchAgent
python3 -B pacman.py -q -l me_cung_41_seed_11 -p AStarFoodSearchAgent
```

Cả 9 bản đồ đều có một điểm xuất phát và sáu chấm thức ăn. Thay giá trị seed để đổi cách bố trí mê cung trong cùng một cỡ.

| Kích thước | Tên bản đồ dùng với `-l` |
|---|---|
| 41 × 41 | `me_cung_41_seed_11`, `me_cung_41_seed_23`, `me_cung_41_seed_37` |
| 61 × 61 | `me_cung_61_seed_11`, `me_cung_61_seed_23`, `me_cung_61_seed_37` |
| 81 × 81 | `me_cung_81_seed_11`, `me_cung_81_seed_23`, `me_cung_81_seed_37` |

## Chạy lại thí nghiệm trong báo cáo

Các lệnh `pacman.py` cho phép xem đường đi và kết quả ăn thức ăn bằng các agent của Project 1. Script thí nghiệm dùng cùng bố trí mê cung và có thêm các nhiệm vụ một đích, giá ô thay đổi và ghé bốn góc. Riêng A*–MST trong thí nghiệm tính trước các bảng khoảng cách. Vì vậy thời gian từ `pacman.py` và thời gian trong báo cáo có thể khác nhau.

Từ thư mục `Project1`, ghi kết quả mới vào một thư mục riêng để giữ số liệu dùng trong báo cáo.

```sh
python3 -B thi_nghiem.py --output ket_qua_chay_lai
```

Mỗi lượt đầy đủ sinh 9 bản đồ vào thư mục con `ban_do/` và ghi 108 dòng vào `ket_qua.csv`. Chạy kiểm tra nhanh một bản đồ với cả bốn bài toán.

```sh
python3 -B thi_nghiem.py --quick --no-memory --output /tmp/pacman-thu
```

[Báo cáo Word](../Bao_cao_thuc_hanh_Pac_Man_ban_chinh_sua.docx) · [Số liệu CSV](ket_qua/ket_qua.csv)

## Đọc chương trình theo thứ tự

1. `MeCung` sinh tường, lối đi và thức ăn. Tọa độ ghi theo (cột, hàng) từ góc trên trái.
2. `BaiToan` mô tả trạng thái, đích và cách sinh bước đi theo giao diện `SearchProblem`.
3. `tim_thuc_an_astar` đo trước khoảng cách từ mỗi chấm bằng BFS rồi dùng Prim cho phần cây khung nhỏ nhất. `tim_thuc_an_tham_lam` lặp BFS đến chấm gần nhất.
4. `chay_mot_luot` đo thời gian tìm đường, sau đó đi lại đường để xác nhận đích và tính chi phí. `chay_kich_ban` kiểm tra chéo các thuật toán tối ưu.

## Đọc số liệu

| Cột CSV | Ý nghĩa |
|---|---|
| `co`, `seed`, `so_o_mo` | Số ô mỗi cạnh, mã gieo ngẫu nhiên, số ô đi được |
| `kich_ban`, `thuat_toan`, `trang_thai` | Bài toán, thuật toán và kết quả chạy |
| `so_buoc`, `chi_phi` | Số bước và tổng giá các ô đến |
| `so_nut` | Số lượt gọi sinh nút con của tìm kiếm chính, cộng qua các đoạn đối với BFS tham lam |
| `thoi_gian_ms` | Trung vị thời gian lập đường, tính cả tiền xử lý A*-MST |
| `so_o_bfs_tien_xu_ly`, `tien_xu_ly_ms` | Tổng ô duyệt của BFS tính trước khoảng cách và trung vị thời gian của phần này |
| `bo_nho_dinh_kib` | Số KiB đỉnh do Python theo dõi bằng `tracemalloc` trong lượt đo riêng |
| `chi_phi_toi_uu`, `chenh_chi_phi_pct` | Chi phí tối ưu đối chiếu và phần trăm chênh lệch của đường tìm được |

Một ca dừng khi cần mở rộng thêm nút sau ngưỡng 200.000. CSV ghi `VUOT_GIOI_HAN` và để trống số bước, chi phí và phần trăm chênh lệch của ca đó.
