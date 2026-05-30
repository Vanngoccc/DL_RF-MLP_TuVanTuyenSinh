
ALL_SUBJECT_COMBOS_2025 = {
    # KHỐI A
    'A00': {'subjects': ['Toan', 'Ly', 'Hoa'], 'name': 'A00: Toán, Lý, Hóa'},
    'A01': {'subjects': ['Toan', 'Ly', 'Anh'], 'name': 'A01: Toán, Lý, Anh'},
    'A02': {'subjects': ['Toan', 'Ly', 'Sinh'], 'name': 'A02: Toán, Lý, Sinh'},
    'A07': {'subjects': ['Toan', 'Su', 'Dia'], 'name': 'A07: Toán, Sử, Địa'},
    
    # KHỐI B
    'B00': {'subjects': ['Toan', 'Hoa', 'Sinh'], 'name': 'B00: Toán, Hóa, Sinh'},
    'B03': {'subjects': ['Toan', 'Sinh', 'Van'], 'name': 'B03: Toán, Sinh, Văn'},
    'B08': {'subjects': ['Toan', 'Sinh', 'Anh'], 'name': 'B08: Toán, Sinh, Anh'},

    # KHỐI C
    'C00': {'subjects': ['Van', 'Su', 'Dia'], 'name': 'C00: Văn, Sử, Địa'},
    'C01': {'subjects': ['Van', 'Toan', 'Ly'], 'name': 'C01: Văn, Toán, Lý'},
    'C02': {'subjects': ['Van', 'Toan', 'Hoa'], 'name': 'C02: Văn, Toán, Hóa'},
    'C03': {'subjects': ['Van', 'Toan', 'Su'], 'name': 'C03: Văn, Toán, Sử'},
    'C04': {'subjects': ['Van', 'Toan', 'Dia'], 'name': 'C04: Văn, Toán, Địa'},
    'C14': {'subjects': ['Van', 'Toan', 'GDCD'], 'name': 'C14: Văn, Toán, GDCD'},

    # KHỐI D 
    'D01': {'subjects': ['Toan', 'Van', 'Anh'], 'name': 'D01: Toán, Văn, Anh'},
    'D07': {'subjects': ['Toan', 'Hoa', 'Anh'], 'name': 'D07: Toán, Hóa, Anh'},
    'D08': {'subjects': ['Toan', 'Sinh', 'Anh'], 'name': 'D08: Toán, Sinh, Anh'},
    'D09': {'subjects': ['Toan', 'Su', 'Anh'], 'name': 'D09: Toán, Sử, Anh'},
    'D10': {'subjects': ['Toan', 'Dia', 'Anh'], 'name': 'D10: Toán, Địa, Anh'},
    'D14': {'subjects': ['Van', 'Su', 'Anh'], 'name': 'D14: Văn, Sử, Anh'},
    'D15': {'subjects': ['Van', 'Dia', 'Anh'], 'name': 'D15: Văn, Địa, Anh'},
    'D78': {'subjects': ['Van', 'KHXH', 'Anh'], 'name': 'D78: Văn, KHXH, Anh'},

    # KHỐI NĂNG KHIẾU 
    'V00': {'subjects': ['Toan', 'Ly', 'Ve'], 'name': 'V00: Toán, Lý, Vẽ MT'},
    'H00': {'subjects': ['Van', 'Ve1', 'Ve2'], 'name': 'H00: Văn, Vẽ 1, Vẽ 2'},
    'M01': {'subjects': ['Van', 'Toan', 'NangKhieu'], 'name': 'M01: Văn, Toán, Năng khiếu MN'},
    'T01': {'subjects': ['Toan', 'Van', 'NangKhieu'], 'name': 'T01: Toán, Văn, Năng khiếu TDTT'},
}

def get_combo_list():
    return [{"code": k, "name": v['name']} for k, v in ALL_SUBJECT_COMBOS_2025.items()]