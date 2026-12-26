"""Đối chiếu dữ liệu DT150; không phải phần mềm đánh giá hay kiểm thử xâm nhập."""
from collections import Counter
from pathlib import Path
import json
import re
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def rows(book, name, header=4):
    return [r for r in book[name].iter_rows(min_row=header + 1, values_only=True) if r[0] is not None]


def applies(expr, features):
    """& được xét trước |; ALL là luôn chọn."""
    if expr == "ALL":
        return True
    return any(all(code.strip() in features for code in term.split("&"))
               for term in str(expr).split("|"))


def maturity(gates):
    if any(v not in (0, 1, None, "U", "") for v in gates):
        return "INVALID"
    if any(gates[i] == 0 and gates[j] == 1
           for i in range(len(gates)) for j in range(i + 1, len(gates))):
        return "INVALID"
    if any(v in (None, "U", "") for v in gates):
        return "U"
    return sum(gates)


def calculate():
    wb = load_workbook(DATA / "DT150_CuoiKy_1.xlsx", data_only=True, read_only=True)
    scores = load_workbook(DATA / "DT150_DuLieu_ThucNghiem_BoSung.xlsx", data_only=True, read_only=True)
    catalog = load_workbook(DATA / "nguon_nist" / "NIST_SP-800-53_rev5-derived-OSCAL.xlsx", data_only=True, read_only=True)
    baseline = load_workbook(DATA / "nguon_nist" / "NIST SP 800-53B-Jan2022.xlsx", data_only=True, read_only=True)
    processes = {r[0]: r for r in rows(wb, "Quy trinh")}
    features = {r[0] for r in rows(wb, "Dac diem")}
    selected = {r[0] for r in rows(wb, "NIST chon")}
    map_rows = rows(wb, "Bien phap theo QT")
    threats = rows(wb, "Moi de doa")
    official = {r[0] for r in rows(catalog, "SP-800-53_rev5", 1)}
    status = {r[1]: r[3] for r in rows(baseline, "SP 800-53B", 1)}
    criteria = {r[0] for r in rows(wb, "Tieu chi")}
    require(len(processes) == 48 and len(criteria) == 48 and criteria == set(processes), "Sai danh mục/tiêu chí quy trình")
    layers = Counter(r[1] for r in processes.values())
    priorities = Counter(r[2] for r in processes.values())
    require(layers == {"SP": 6, "TP": 15, "OP": 27}, "Sai phân tầng")
    require(priorities == {1: 23, 2: 3, 3: 18, 4: 4}, "Sai phân mức")
    require(len(features) == 31 and len(selected) == 174, "Sai số đặc điểm hoặc mã NIST")
    require(len(map_rows) == len({(r[0], r[3]) for r in map_rows}) == 394, "Trùng/sai số liên kết")
    require({r[3] for r in map_rows} == selected and all(r[0] in processes for r in map_rows), "Liên kết không khớp danh mục")
    require(selected <= official and selected <= set(status), "Mã không có trong dữ liệu nguồn")
    require(all(not str(status[code] or "").strip() for code in selected), "Danh mục có mã Withdrawn")
    require(len(threats) == len({(r[0], r[3]) for r in threats}) == 53, "Sai số yêu cầu phòng vệ")
    require(len({r[0] for r in threats}) == 14, "Sai số nhóm mối đe dọa")
    require(all(r[3] in selected for r in threats), "Có yêu cầu thiếu mã trong toàn mô hình")
    related = {p.strip() for r in threats for p in r[4].split(";")}
    require(len(related) == 34 and related <= set(processes), "Sai số quy trình liên quan")

    def scope(profile):
        require(profile <= features, "Đặc điểm không có trong danh mục")
        qs = {key for key, r in processes.items() if applies(r[7], profile)}
        while True:
            extra = {p.strip() for q in qs for p in str(processes[q][8] or "").split(";") if p.strip()}
            require(extra <= set(processes), "Mã quy trình kèm không hợp lệ")
            if extra <= qs:
                break
            qs |= extra
        codes = {r[3] for r in map_rows if r[0] in qs and applies(r[6], profile)}
        codes |= {re.sub(r"\(\d+\)$", "", x) for x in codes if re.search(r"\(\d+\)$", x)}
        require(codes <= selected, "Mã cơ bản không nằm trong danh mục")
        required = [r for r in threats if applies(r[2], profile)]
        covered = [r for r in required if r[3] in codes]
        return qs, codes, len(required), len(covered)

    profiles = {r[0]: set(r[3].split()) for r in rows(wb, "Ho so")}
    results = {}
    expected = {"A": (29, 119, 36, 36, 86, 98, 184),
                "B": (40, 148, 44, 44, 123, 265, 364),
                "C": (48, 174, 53, 53, 182, 547, 680)}
    for name, profile in profiles.items():
        qs, codes, required, covered = scope(profile)
        data = [r for r in scores[f"Cham diem {name}"].iter_rows(min_row=7, values_only=True) if r[1] in qs]
        require(len(data) == len(qs) and {r[1] for r in data} == qs, f"Phạm vi bảng chấm {name} không khớp")
        total_w = first = after = 0
        for r in data:
            weight = r[3]
            a, b = maturity(r[4:9]), maturity(r[11:16])
            require(weight in (2, 3, 5) and isinstance(a, int) and isinstance(b, int), f"Dữ liệu chấm không hợp lệ: {r[1]}")
            require((r[9], r[10], r[16], r[17]) == (a, a*weight, b, b*weight), f"Điểm trong Excel không khớp: {r[1]}")
            total_w += weight
            first += weight * a
            after += weight * b
        require((len(qs), len(codes), required, covered, total_w, first, after) == expected[name], f"Kết quả {name} lệch báo cáo")
        results[name] = dict(quy_trinh=len(qs), ma_nist=len(codes), yeu_cau=required,
                             co_ma=covered, tong_trong_so=total_w, tong_dau=first,
                             tong_sau=after, diem_dau=round(first/total_w, 3),
                             diem_sau=round(after/total_w, 3))
    qs, codes, required, covered = scope(profiles["B"] | {"DEV"})
    require((len(qs), len(codes), required, covered) == (41, 152, 48, 48), "Sai ví dụ B thêm DEV")
    supplementary = [r for r in scores["Thu bo sung"].iter_rows(min_row=7, max_row=12, values_only=True)]
    require(all(r[1] in official and r[1] in status and not str(status[r[1]] or "").strip() for r in supplementary), "Sai mã thử bổ sung")
    hits = sum(r[1] in selected for r in supplementary)
    missing = [r[1] for r in supplementary if r[1] not in selected]
    require(hits == 5 and missing == ["CM-7(5)"], "Sai kết quả thử bổ sung")
    require(maturity([1, 1, 0, 0, 0]) == 2 and maturity([1, 0, 1, 0, 0]) == "INVALID"
            and maturity([1, "U", 0, 0, 0]) == "U", "Sai quy tắc G1–G5")
    return {
        "ket_qua": "KIEM TRA DU LIEU DAT",
        "quy_trinh": len(processes), "tang": dict(layers), "muc": dict(priorities),
        "ma_nist": len(selected), "lien_ket": len(map_rows), "dac_diem": len(features),
        "nhom_moi_de_doa": 14, "yeu_cau": 53, "quy_trinh_lien_he": len(related),
        "ho_so": results, "B_them_DEV": dict(quy_trinh=len(qs), ma_nist=len(codes), yeu_cau=required, co_ma=covered),
        "thu_bo_sung": dict(co_ma=hits, can_xet=len(supplementary), thieu=missing),
        "luu_y": "Dữ liệu giả lập và kiểm tra độ bao phủ danh mục; không xác nhận hiệu quả phòng thủ thực tế."
    }


if __name__ == "__main__":
    print(json.dumps(calculate(), ensure_ascii=False, indent=2))
