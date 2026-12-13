#!/usr/bin/env python3
"""Thí nghiệm tìm kiếm trên mê cung lớn, dùng lại thuật toán của Project 1."""

import argparse
import csv
from collections import deque
from functools import partial
from pathlib import Path
import random
from statistics import median
import sys
from time import perf_counter
import tracemalloc

THU_MUC = Path(__file__).resolve().parent

# Python tìm các mô-đun Project 1 cạnh script. Tắt ghi bytecode để
# lần chạy thí nghiệm không tạo thêm tệp trong __pycache__.
sys.dont_write_bytecode = True

import search
from game import Directions
from searchAgents import cornersHeuristic, manhattanHeuristic


# Tọa độ là (cột, hàng), với hàng tăng dần từ trên xuống.
CAC_BUOC = (
    (Directions.NORTH, 0, -1),
    (Directions.SOUTH, 0, 1),
    (Directions.EAST, 1, 0),
    (Directions.WEST, -1, 0),
)
DO_LECH = {huong: (dx, dy) for huong, dx, dy in CAC_BUOC}
CAC_CO = (41, 61, 81)
CAC_SEED = (11, 23, 37)
GIOI_HAN_NUT = 200_000


class MeCung:
    """Lưới vuông có tường bao, lối đi liên thông và sáu chấm thức ăn."""

    def __init__(self, co, seed):
        self.co = co
        self.seed = seed
        self.xuat_phat = (1, 1)
        self.dich = (co - 2, co - 2)
        self.bon_goc = ((1, 1), (co - 2, 1), (1, co - 2), self.dich)
        self.luoi = [["%"] * co for _ in range(co)]
        rng = random.Random(seed)

        # Đục đường theo DFS có quay lui. Mỗi bước đi hai ô đến một phòng
        # chưa thăm, rồi mở cả ô tường nằm giữa hai phòng.
        ngan_xep = [self.xuat_phat]
        self.luoi[1][1] = " "
        while ngan_xep:
            cot, hang = ngan_xep[-1]
            ung_vien = []
            for _, dx, dy in CAC_BUOC:
                cot_moi, hang_moi = cot + 2 * dx, hang + 2 * dy
                trong_tuong_bao = 0 < cot_moi < co - 1 and 0 < hang_moi < co - 1
                if trong_tuong_bao and self.luoi[hang_moi][cot_moi] == "%":
                    ung_vien.append((cot_moi, hang_moi))
            if not ung_vien:
                ngan_xep.pop()
                continue
            cot_moi, hang_moi = rng.choice(ung_vien)
            self.luoi[(hang + hang_moi) // 2][(cot + cot_moi) // 2] = " "
            self.luoi[hang_moi][cot_moi] = " "
            ngan_xep.append((cot_moi, hang_moi))

        # Ô có đúng một chỉ số chẵn có thể nối hai phòng kề nhau.
        # Mở thêm 12% số vách còn đóng loại này để tạo đường vòng.
        vach_noi = []
        for hang in range(1, co - 1):
            for cot in range(1, co - 1):
                if (cot % 2 != hang % 2) and self.luoi[hang][cot] == "%":
                    vach_noi.append((cot, hang))
        for cot, hang in rng.sample(vach_noi, round(0.12 * len(vach_noi))):
            self.luoi[hang][cot] = " "

        # Chia lưới thành 2 dải hàng và 3 dải cột. Mỗi vùng lấy một
        # phòng làm chấm để thức ăn phân bố trên toàn bản đồ.
        cac_vung = [[] for _ in range(6)]
        for hang in range(1, co - 1, 2):
            for cot in range(1, co - 1, 2):
                if (cot, hang) != self.xuat_phat:
                    vung = 3 * (2 * hang // co) + 3 * cot // co
                    cac_vung[vung].append((cot, hang))
        self.thuc_an = tuple(rng.choice(vung) for vung in cac_vung)
        self.so_o_mo = sum(hang.count(" ") for hang in self.luoi)

    def di_duoc(self, vi_tri):
        cot, hang = vi_tri
        return 0 <= cot < self.co and 0 <= hang < self.co and self.luoi[hang][cot] != "%"

    def hang_xom(self, vi_tri):
        cot, hang = vi_tri
        for huong, dx, dy in CAC_BUOC:
            vi_tri_moi = (cot + dx, hang + dy)
            if self.di_duoc(vi_tri_moi):
                yield vi_tri_moi, huong

    def gia_buoc(self, vi_tri_den, dia_hinh):
        if dia_hinh == "dong_gia":
            return 1

        # Hai dải địa hình đắt và một lối cắt ở giữa.
        # Chi phí của một bước lấy theo ô đến.
        cot, hang = vi_tri_den
        nua_duoi = hang >= self.co // 2
        gan_giua = abs(cot - self.co // 2) <= self.co // 8
        o_dat_nua_duoi = nua_duoi and not gan_giua
        o_dat_nua_tren = not nua_duoi and gan_giua
        if o_dat_nua_duoi or o_dat_nua_tren:
            return 5
        return 1

    def luu_layout(self, duong_dan):
        # Định dạng Berkeley dùng % cho tường, P cho Pac-Man và . cho thức ăn.
        luoi = [hang.copy() for hang in self.luoi]
        for cot, hang in self.thuc_an:
            luoi[hang][cot] = "."
        cot, hang = self.xuat_phat
        luoi[hang][cot] = "P"
        duong_dan.write_text("\n".join("".join(hang) for hang in luoi) + "\n", encoding="ascii")


class VuotGioiHanNut(Exception):
    """Lượt chạy cần mở rộng thêm nút sau khi sử dụng hết ngân sách."""


class BaiToan(search.SearchProblem):
    """Nối mê cung mới với giao diện tìm kiếm đã có trong search.py."""

    def __init__(self, me_cung, kich_ban, gioi_han_nut=GIOI_HAN_NUT):
        self.me_cung = me_cung
        self.kich_ban = kich_ban
        self.gioi_han_nut = gioi_han_nut
        self.so_nut = 0
        self.so_o_bfs_tien_xu_ly = 0
        self.tien_xu_ly_ms = 0.0
        self.goal = me_cung.dich
        self.corners = me_cung.bon_goc
        self.tap_goc = frozenset(self.corners)
        self.tap_thuc_an = frozenset(me_cung.thuc_an)
        self.dia_hinh = "co_trong_so" if kich_ban == "mot_dich_co_trong_so" else "dong_gia"
        self.diem_dau = me_cung.xuat_phat

    def getStartState(self):
        if self.kich_ban == "bon_goc":
            return self.diem_dau, self.tap_goc.intersection((self.diem_dau,))
        if self.kich_ban == "an_het_thuc_an":
            return self.diem_dau, self.tap_thuc_an
        return self.diem_dau

    def isGoalState(self, trang_thai):
        if self.kich_ban == "bon_goc":
            return trang_thai[1] == self.tap_goc
        if self.kich_ban == "an_het_thuc_an":
            return not trang_thai[1]
        if self.kich_ban == "cham_gan_nhat":
            return trang_thai in self.tap_thuc_an
        return trang_thai == self.goal

    def mo_rong_vi_tri(self, vi_tri):
        if self.so_nut >= self.gioi_han_nut:
            raise VuotGioiHanNut()
        self.so_nut += 1
        return self.me_cung.hang_xom(vi_tri)

    def getSuccessors(self, trang_thai):
        nhieu_muc_tieu = self.kich_ban in ("bon_goc", "an_het_thuc_an")
        vi_tri = trang_thai[0] if nhieu_muc_tieu else trang_thai
        ket_qua = []
        for vi_tri_moi, huong in self.mo_rong_vi_tri(vi_tri):
            trang_thai_moi = vi_tri_moi
            if self.kich_ban == "bon_goc":
                goc_da_ghe = trang_thai[1]
                if vi_tri_moi in self.tap_goc:
                    goc_da_ghe = goc_da_ghe.union((vi_tri_moi,))
                trang_thai_moi = (vi_tri_moi, goc_da_ghe)
            elif self.kich_ban == "an_het_thuc_an":
                thuc_an_con_lai = trang_thai[1]
                if vi_tri_moi in thuc_an_con_lai:
                    thuc_an_con_lai = thuc_an_con_lai.difference((vi_tri_moi,))
                trang_thai_moi = (vi_tri_moi, thuc_an_con_lai)

            gia = self.me_cung.gia_buoc(vi_tri_moi, self.dia_hinh)
            ket_qua.append((trang_thai_moi, huong, gia))
        return ket_qua

    def kiem_tra_duong(self, cac_buoc):
        """Đi lại từng bước để kiểm tra tường, mục tiêu và tính tổng giá."""
        cot, hang = self.diem_dau
        da_ghe = {(cot, hang)}
        tong_gia = 0
        for huong in cac_buoc:
            dx, dy = DO_LECH[huong]
            cot, hang = cot + dx, hang + dy
            if not self.me_cung.di_duoc((cot, hang)):
                raise ValueError("Đường tìm được đi xuyên tường.")
            da_ghe.add((cot, hang))
            tong_gia += self.me_cung.gia_buoc((cot, hang), self.dia_hinh)
        if self.kich_ban == "bon_goc":
            dat_dich = self.tap_goc.issubset(da_ghe)
        elif self.kich_ban == "an_het_thuc_an":
            dat_dich = self.tap_thuc_an.issubset(da_ghe)
        else:
            dat_dich = self.isGoalState((cot, hang))
        return dat_dich, tong_gia

    def getCostOfActions(self, actions):
        _, tong_gia = self.kiem_tra_duong(actions)
        return tong_gia


def tinh_khoang_cach(me_cung, dich):
    """Một lượt BFS từ đích đo số bước ngắn nhất đến mọi ô đi được."""
    khoang_cach = {dich: 0}
    hang_doi = deque([dich])
    while hang_doi:
        vi_tri = hang_doi.popleft()
        for hang_xom, _ in me_cung.hang_xom(vi_tri):
            if hang_xom not in khoang_cach:
                khoang_cach[hang_xom] = khoang_cach[vi_tri] + 1
                hang_doi.append(hang_xom)
    return khoang_cach


def trong_so_cay_khung(thuc_an, khoang_cach):
    """Prim nối tất cả chấm bằng các cạnh có tổng trọng số nhỏ nhất."""
    cham_dau, *cac_cham_khac = sorted(thuc_an)
    gia_noi = {cham: khoang_cach[cham_dau][cham] for cham in cac_cham_khac}
    tong = 0
    while gia_noi:
        # Từ các chấm ngoài cây, lấy chấm có cạnh nối rẻ nhất.
        cham_moi = min(gia_noi, key=gia_noi.get)
        tong += gia_noi.pop(cham_moi)
        for cham in gia_noi:
            gia_noi[cham] = min(gia_noi[cham], khoang_cach[cham_moi][cham])
    return tong


def tim_thuc_an_astar(bai_toan):
    # Lưới đi được theo hai chiều. Thay vì BFS cho từng cặp (Pac-Man,
    # chấm), ta BFS một lần từ mỗi chấm và tra khoảng cách theo chiều ngược.
    bat_dau = perf_counter()
    khoang_cach = {
        cham: tinh_khoang_cach(bai_toan.me_cung, cham)
        for cham in sorted(bai_toan.tap_thuc_an)
    }
    bai_toan.tien_xu_ly_ms = (perf_counter() - bat_dau) * 1000
    bai_toan.so_o_bfs_tien_xu_ly = sum(len(bang) for bang in khoang_cach.values())
    cay_da_tinh = {}

    def heuristic(trang_thai, _bai_toan):
        vi_tri, thuc_an = trang_thai
        if not thuc_an:
            return 0
        den_cham_gan_nhat = min(khoang_cach[cham][vi_tri] for cham in thuc_an)
        if thuc_an not in cay_da_tinh:
            cay_da_tinh[thuc_an] = trong_so_cay_khung(thuc_an, khoang_cach)
        return den_cham_gan_nhat + cay_da_tinh[thuc_an]

    return search.aStarSearch(bai_toan, heuristic)


def tim_thuc_an_tham_lam(bai_toan):
    """Dùng lại BFS nhiều lần, mỗi lần dừng tại một chấm gần nhất."""
    doan = BaiToan(bai_toan.me_cung, "cham_gan_nhat", bai_toan.gioi_han_nut)
    duong = []
    while doan.tap_thuc_an:
        try:
            cac_buoc = search.breadthFirstSearch(doan)
        finally:
            # doan dùng lại bộ đếm cũ, nên ngân sách áp dụng cho cả hành trình.
            bai_toan.so_nut = doan.so_nut
        if not cac_buoc:
            raise ValueError("Không tìm thấy chấm tiếp theo trên bản đồ liên thông.")
        for huong in cac_buoc:
            cot, hang = doan.diem_dau
            dx, dy = DO_LECH[huong]
            doan.diem_dau = (cot + dx, hang + dy)
            doan.tap_thuc_an = doan.tap_thuc_an.difference((doan.diem_dau,))
        duong.extend(cac_buoc)
    return duong


# Mỗi nhóm cùng dùng một mục tiêu và luật chi phí.
CA_CHAY = {
    "mot_dich": (
        ("DFS", search.depthFirstSearch),
        ("BFS", search.breadthFirstSearch),
        ("UCS", search.uniformCostSearch),
        ("A*-Manhattan", partial(search.aStarSearch, heuristic=manhattanHeuristic)),
    ),
    "mot_dich_co_trong_so": (
        ("BFS", search.breadthFirstSearch),
        ("UCS", search.uniformCostSearch),
        ("A*-Manhattan", partial(search.aStarSearch, heuristic=manhattanHeuristic)),
    ),
    "bon_goc": (
        ("BFS", search.breadthFirstSearch),
        ("A*-BonGoc", partial(search.aStarSearch, heuristic=cornersHeuristic)),
    ),
    "an_het_thuc_an": (
        ("UCS", search.uniformCostSearch),
        ("A*-MST", tim_thuc_an_astar),
        ("BFS-ThamLam", tim_thuc_an_tham_lam),
    ),
}
DOI_CHIEU = {
    "mot_dich": ("BFS", "UCS", "A*-Manhattan"),
    "mot_dich_co_trong_so": ("UCS", "A*-Manhattan"),
    "bon_goc": ("BFS", "A*-BonGoc"),
    "an_het_thuc_an": ("UCS", "A*-MST"),
}


def chay_mot_luot(me_cung, kich_ban, tim_duong, do_bo_nho=False):
    bai_toan = BaiToan(me_cung, kich_ban)
    if do_bo_nho:
        tracemalloc.start()
    bat_dau = perf_counter()
    try:
        cac_buoc = tim_duong(bai_toan)
        trang_thai = "OK"
    except VuotGioiHanNut:
        cac_buoc = None
        trang_thai = "VUOT_GIOI_HAN"
    finally:
        mili_giay = (perf_counter() - bat_dau) * 1000
        # Đọc đỉnh trước khi mô phỏng đường đi để chỉ đo phần tìm kiếm.
        byte_dinh = None
        if do_bo_nho:
            _, byte_dinh = tracemalloc.get_traced_memory()
            tracemalloc.stop()

    so_buoc = chi_phi = None
    if cac_buoc is not None:
        dat_dich, chi_phi = bai_toan.kiem_tra_duong(cac_buoc)
        if not dat_dich:
            raise ValueError(f"Đường trả về không đạt mục tiêu {kich_ban}.")
        so_buoc = len(cac_buoc)
    ket_qua = (trang_thai, so_buoc, chi_phi, bai_toan.so_nut, bai_toan.so_o_bfs_tien_xu_ly)
    return ket_qua, mili_giay, byte_dinh, bai_toan.tien_xu_ly_ms


def chay_kich_ban(me_cung, kich_ban, so_lan_lap, do_bo_nho):
    cac_dong = []
    for ten_thuat_toan, tim_duong in CA_CHAY[kich_ban]:
        thoi_gian = []
        thoi_gian_tien_xu_ly = []
        ket_qua_truoc = None
        for _ in range(so_lan_lap):
            ket_qua, mili_giay, _, tien_xu_ly_ms = chay_mot_luot(me_cung, kich_ban, tim_duong)
            if ket_qua_truoc is not None and ket_qua != ket_qua_truoc:
                raise ValueError("Cùng một đầu vào đã cho kết quả khác giữa các lần chạy.")
            ket_qua_truoc = ket_qua
            thoi_gian.append(mili_giay)
            thoi_gian_tien_xu_ly.append(tien_xu_ly_ms)

        byte_dinh = None
        if do_bo_nho:
            # Đo riêng để chi phí của tracemalloc không làm lệch cột thời gian.
            ket_qua_do, _, byte_dinh, _ = chay_mot_luot(me_cung, kich_ban, tim_duong, do_bo_nho=True)
            if ket_qua_do != ket_qua:
                raise ValueError("Lượt đo bộ nhớ cho kết quả khác lượt đo thời gian.")

        trang_thai, so_buoc, chi_phi, so_nut, so_o_bfs = ket_qua
        cac_dong.append({
            "co": me_cung.co, "seed": me_cung.seed, "so_o_mo": me_cung.so_o_mo,
            "kich_ban": kich_ban, "thuat_toan": ten_thuat_toan, "trang_thai": trang_thai,
            "so_buoc": so_buoc, "chi_phi": chi_phi, "so_nut": so_nut,
            "thoi_gian_ms": round(median(thoi_gian), 3),
            "so_o_bfs_tien_xu_ly": so_o_bfs,
            "tien_xu_ly_ms": round(median(thoi_gian_tien_xu_ly), 3),
            "bo_nho_dinh_kib": round(byte_dinh / 1024, 2) if byte_dinh is not None else None,
        })

    # Kiểm tra chéo các lời giải tối ưu đã hoàn thành trên cùng bản đồ.
    chi_phi_toi_uu = {
        dong["chi_phi"] for dong in cac_dong
        if dong["thuat_toan"] in DOI_CHIEU[kich_ban] and dong["trang_thai"] == "OK"
    }
    if len(chi_phi_toi_uu) > 1:
        raise ValueError(f"Các thuật toán tối ưu trả chi phí khác nhau cho {kich_ban}.")
    moc_toi_uu = next(iter(chi_phi_toi_uu), None)
    for dong in cac_dong:
        gia = dong["chi_phi"]
        dong["chi_phi_toi_uu"] = moc_toi_uu
        dong["chenh_chi_phi_pct"] = None
        if gia is not None and moc_toi_uu is not None:
            if gia < moc_toi_uu:
                raise ValueError("Phát hiện đường rẻ hơn mốc tối ưu.")
            dong["chenh_chi_phi_pct"] = round(100 * (gia - moc_toi_uu) / moc_toi_uu, 3)
    return cac_dong


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=THU_MUC / "ket_qua",
                        help="Thư mục ghi CSV và các bản đồ .lay.")
    parser.add_argument("--quick", action="store_true", help="Chỉ chạy cỡ 41, seed 11, một lượt.")
    parser.add_argument("--no-memory", action="store_true", help="Bỏ lượt đo bộ nhớ riêng.")
    args = parser.parse_args()
    cac_co = CAC_CO[:1] if args.quick else CAC_CO
    cac_seed = CAC_SEED[:1] if args.quick else CAC_SEED
    so_lan_lap = 1 if args.quick else 3

    thu_muc_ban_do = args.output / "ban_do"
    thu_muc_ban_do.mkdir(parents=True, exist_ok=True)
    tat_ca_ket_qua = []
    for co in cac_co:
        for seed in cac_seed:
            me_cung = MeCung(co, seed)
            if len(tinh_khoang_cach(me_cung, me_cung.xuat_phat)) != me_cung.so_o_mo:
                raise ValueError("Bản đồ sinh ra có ô mở không tới được.")
            me_cung.luu_layout(thu_muc_ban_do / f"me_cung_{co}_seed_{seed}.lay")
            for kich_ban in CA_CHAY:
                tat_ca_ket_qua.extend(chay_kich_ban(me_cung, kich_ban, so_lan_lap, not args.no_memory))
            print(f"Đã chạy mê cung {co} × {co}, seed {seed}, {me_cung.so_o_mo} ô mở.", flush=True)

    tep_csv = args.output / "ket_qua.csv"
    with tep_csv.open("w", encoding="utf-8", newline="") as tep:
        writer = csv.DictWriter(tep, fieldnames=list(tat_ca_ket_qua[0]))
        writer.writeheader()
        writer.writerows(tat_ca_ket_qua)
    print(f"Đã ghi {len(tat_ca_ket_qua)} dòng kết quả vào {tep_csv}.")


if __name__ == "__main__":
    main()
