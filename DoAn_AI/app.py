from flask import Flask, request, jsonify, render_template, redirect 
from flask_cors import CORS 
import pandas as pd
import numpy as np
import json
import os
import random 
import joblib
import tensorflow as tf

# --- Import tổ hợp môn ---
try:
    from data_combos import ALL_SUBJECT_COMBOS_2025 
except ImportError:
    ALL_SUBJECT_COMBOS_2025 = {}

app = Flask(__name__)
app.jinja_env.auto_reload = True
app.config['TEMPLATES_AUTO_RELOAD'] = True
CORS(app)

# ======================================================
# 1. PHẦN ĐIỀU HƯỚNG GIAO DIỆN 
# ======================================================

@app.route('/')
@app.route('/index.html')
def home():
    return render_template('index.html')

@app.route('/login')
def login_page():
    return render_template('login.html')

@app.route('/<path:page_name>.html')
def redirect_html(page_name):
    return redirect(f'/{page_name}')

@app.route('/gioi-thieu')
def about():
    return render_template('gioi-thieu.html')

@app.route('/du-lieu')
def data_page():
    return render_template('du-lieu.html')

@app.route('/lien-he')
def contact():
    return render_template('lien-he.html')

@app.route('/input')
def input_page():
    return render_template('input.html')

@app.route('/survey')
def survey_page():
    return render_template('survey.html')

@app.route('/result')
def result_page():
    return render_template('result.html')

@app.route('/history')
def history_page():
    return render_template('history.html')

# ======================================================
# 2. CẤU HÌNH & DATA
# ======================================================
USER_DB_FILE = "users.json"
DATA_FILE_UNI = "UniversityData_Full.csv"
RF_MODEL_FILE = "rf_model.pkl"
MLP_MODEL_FILE = "mlp_model.h5"
CLASSES_FILE = "classes.npy"

FEATURE_NAMES = ['Năng động', 'Hướng nội', 'Sáng tạo', 'Logic', 'Tò mò', 
                 'Cảm thông', 'Yêu Công nghệ', 'Yêu Xã hội', 'Yêu Sức khỏe', 'Yêu Nghệ thuật']

# Profile mẫu để tính toán radar chart
MAJOR_PROFILES = {
    "Kế toán - Kiểm toán": [3, 3, 2, 5, 3, 2, 3, 3, 2, 1],
    "Tài chính - Ngân hàng - Bảo hiểm": [4, 2, 3, 5, 3, 2, 3, 4, 2, 1],
    "Kinh tế - Quản trị kinh doanh - Thương Mại": [5, 1, 4, 4, 4, 3, 3, 5, 2, 1],
    "Công nghệ thông tin - Tin học": [2, 4, 4, 5, 5, 1, 5, 1, 1, 2],
    "Công nghiệp bán dẫn": [2, 4, 3, 5, 5, 1, 5, 1, 1, 1],
    "Báo chí - Markerting - Quảng cáo - PR": [5, 1, 5, 3, 5, 3, 3, 5, 2, 3],
    "Sư phạm - Giáo dục": [3, 3, 3, 3, 3, 5, 2, 5, 2, 2],
    "Y - dược": [3, 3, 2, 5, 4, 5, 3, 3, 5, 1],
    "Bác sĩ thú y": [3, 2, 2, 4, 4, 5, 2, 2, 5, 1],
    "Công an - Quân đội": [4, 2, 2, 4, 3, 4, 3, 4, 5, 1],
    "Thiết kế đồ họa - Game - Đa phương tiện": [3, 3, 5, 2, 4, 2, 4, 2, 1, 5],
    "Xây dựng - Kiến trúc - Giao thông": [3, 3, 4, 5, 3, 2, 4, 2, 3, 2],
    "Ngoại giao - Ngoại ngữ": [4, 2, 3, 3, 4, 4, 2, 5, 1, 2],
    "Ngoại thương - Xuất nhập khẩu - Kinh tế quốc tế": [5, 1, 4, 4, 4, 2, 3, 5, 2, 1],
    "Du lịch - Khách sạn": [5, 1, 3, 2, 5, 4, 2, 5, 2, 2],
    "Ô tô - Cơ khí - Chế tạo": [3, 3, 3, 5, 4, 1, 5, 1, 3, 1],
    "Điện lạnh - Điện tử - Điện - Tự động hóa": [3, 3, 3, 5, 4, 1, 5, 1, 2, 1],
    "Hàng không - Vũ trụ - Hạt nhân": [3, 3, 3, 5, 5, 1, 5, 1, 3, 1],
    "Công nghệ vật liệu": [2, 4, 3, 5, 4, 1, 5, 1, 1, 1],
    "Mỏ - Địa chất": [3, 2, 2, 4, 5, 2, 4, 1, 4, 1],
    "Hàng hải - Thủy lợi - Thời tiết": [3, 3, 2, 4, 4, 2, 4, 1, 4, 1],
    "Công nghệ chế biến thực phẩm": [3, 3, 3, 4, 3, 2, 4, 2, 2, 1],
    "Công nghệ In - Giấy": [2, 4, 3, 4, 3, 1, 4, 1, 1, 2],
    "Công nghệ sinh - Hóa": [2, 4, 3, 5, 5, 2, 4, 1, 2, 1],
    "Luật - Tòa án": [3, 3, 2, 5, 4, 4, 2, 5, 2, 1],
    "Mỹ thuật - Âm nhạc - Nghệ thuật": [4, 3, 5, 1, 4, 5, 1, 3, 1, 5],
    "Tài nguyên - Môi trường": [3, 3, 2, 4, 4, 4, 3, 3, 2, 1],
    "Tâm lý": [2, 4, 2, 4, 5, 5, 2, 4, 2, 2],
    "Thể dục - Thể thao": [5, 1, 2, 2, 2, 3, 1, 4, 5, 1],
    "Thời trang - May mặc": [3, 3, 5, 2, 4, 2, 2, 3, 1, 5],
    "Thủy sản - Lâm nghiệp - Nông nghiệp": [3, 2, 2, 4, 3, 3, 3, 2, 4, 1],
    "Toán học và thống kê": [2, 5, 2, 5, 4, 1, 4, 1, 1, 1],
    "Nhân sự - Hành chính": [4, 2, 3, 3, 3, 5, 2, 5, 1, 1],
    "Văn hóa - Chính trị - Khoa học Xã hội": [3, 3, 3, 3, 4, 5, 2, 5, 1, 3],
    "Khoa học tự nhiên khác": [2, 4, 3, 5, 5, 1, 4, 1, 1, 1],
    "Mặc định": [3, 3, 3, 3, 3, 3, 3, 3, 3, 3]
}

rf_model = None
mlp_model = None
classes = None
df_uni = pd.DataFrame()

# ======================================================
# 3. HÀM HỖ TRỢ (Giữ nguyên)
# ======================================================
def read_csv_safe(filepath):
    encodings = ['utf-8', 'utf-8-sig', 'latin-1', 'cp1252']
    for enc in encodings:
        try:
            df = pd.read_csv(filepath, encoding=enc)
            df.columns = df.columns.str.strip()
            return df
        except: continue
    return pd.DataFrame()

def load_users():
    if not os.path.exists(USER_DB_FILE): return {}
    try:
        with open(USER_DB_FILE, 'r', encoding='utf-8') as f: return json.load(f)
    except: return {}

def save_users(users):
    with open(USER_DB_FILE, 'w', encoding='utf-8') as f: json.dump(users, f, indent=4, ensure_ascii=False)

def save_user_history(username, result):
    users = load_users()
    if username in users:
        record = {
            "date": pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S'),
            "nganh_goi_y": result.get('nganh_goi_y', 'N/A'),
            "tong_diem": result.get('tong_diem', 0),
            "danh_sach_truong": result.get('danh_sach_truong', [])[:3]
        }
        if "history" not in users[username]: users[username]["history"] = []
        users[username]["history"].append(record)
        save_users(users)

# ======================================================
# 4. KHỞI ĐỘNG HỆ THỐNG
# ======================================================
print("\n--- 🚀 HỆ THỐNG ĐANG KHỞI ĐỘNG ---")

# Tải database trường học
if os.path.exists(DATA_FILE_UNI):
    df_uni = read_csv_safe(DATA_FILE_UNI)
    print(f"Đã tải {len(df_uni)} trường từ database.")

# Tải bộ đôi model từ train_hybrid.py
try:
    if os.path.exists(RF_MODEL_FILE) and os.path.exists(MLP_MODEL_FILE) and os.path.exists(CLASSES_FILE):
        rf_model = joblib.load(RF_MODEL_FILE)
        mlp_model = tf.keras.models.load_model(MLP_MODEL_FILE)
        classes = np.load(CLASSES_FILE, allow_pickle=True)
        print("Đã tải thành công bộ đôi RF + MLP!")
    else:
        print("⚠️ CẢNH BÁO: Thiếu file model! Vui lòng chạy train_hybrid.py trước.")
except Exception as e:
    print(f"Lỗi khi load model: {e}")

# ======================================================
# 5. API ENDPOINTS
# ======================================================

@app.route('/api/register', methods=['POST'])
def register():
    data = request.json
    u, p = data.get('username'), data.get('password')
    if not u or not p: return jsonify({"success": False, "message": "Thiếu thông tin"})
    users = load_users()
    if u in users: return jsonify({"success": False, "message": "Tên đăng nhập đã tồn tại"})
    users[u] = {"password": p, "history": []}
    save_users(users)
    return jsonify({"success": True})

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    users = load_users()
    u, p = data.get('username'), data.get('password')
    if u in users and users[u]['password'] == p:
        return jsonify({"success": True, "username": u})
    return jsonify({"success": False})

@app.route('/api/tu-van', methods=['POST'])
def tu_van():
    data = request.json
    so_thich = data.get('so_thich', [3]*10)
    khoi_thi = data.get('khoi_thi', '')
    diem_cac_mon = data.get('diem_cac_mon', {})
    khu_vuc = data.get('khu_vuc', 'Tất cả')
    username = data.get('username')

    # 1. TÍNH TỔNG ĐIỂM
    tong_diem = 0
    if khoi_thi != "OTHER" and khoi_thi in ALL_SUBJECT_COMBOS_2025:
        for mon in ALL_SUBJECT_COMBOS_2025[khoi_thi]['subjects']:
            tong_diem += float(diem_cac_mon.get(mon, 0))
    else:
        tong_diem = float(data.get('diem_tong', 0))

    # 2. DỰ ĐOÁN AI & LẤY TẤT CẢ NGÀNH (Sắp xếp theo độ phù hợp)
    list_so_sanh = []
    if rf_model is not None and mlp_model is not None:
        so_thich_arr = np.array(so_thich).reshape(1, -1)
        rf_probs = rf_model.predict_proba(so_thich_arr)
        mlp_input = np.hstack((so_thich_arr, rf_probs))
        mlp_prediction = mlp_model.predict(mlp_input)[0]
        
        # QUAN TRỌNG: Lấy toàn bộ các ngành (không giới hạn 10) để tìm kiếm không sót
        all_indices = np.argsort(mlp_prediction)[::-1] 
        
        avg_scores = {}
        if not df_uni.empty:
            avg_scores = df_uni.groupby('nhom_nganh')['diem_chuan2025'].mean().to_dict()

        for i in all_indices:
            nganh_ten = classes[i]
            xac_suat = round(float(mlp_prediction[i]) * 100, 1)
            dtb = avg_scores.get(nganh_ten, 20.0)
            lech = tong_diem - dtb
            
            list_so_sanh.append({
                "nganh": nganh_ten,
                "do_phu_hop": xac_suat,
                "diem_chuan_tb": round(dtb, 2),
                "co_hoi": "Cao" if lech >= 1 else ("Trung bình" if lech >= -1 else "Thấp")
            })

    # 3. THUẬT TOÁN "PUMP" NGÀNH THỰC TẾ (BACKTRACKING TOÀN DIỆN)
    ket_qua = []
    # Mặc định lấy ngành AI thích nhất để đề phòng không tìm thấy gì
    nganh_chinh = list_so_sanh[0]['nganh'] if list_so_sanh else "Mặc định"
    match_rate = list_so_sanh[0]['do_phu_hop'] if list_so_sanh else 85.0

    vung_mien_map = {
        "Miền Bắc": ["Hà Nội", "Hải Phòng", "Thái Bình", "Nam Định", "Hải Dương", "Thái Nguyên", "Quảng Ninh", "Vĩnh Phúc", "Phú Thọ", "Miền Bắc", "Vùng 1", "Vùng 2", "Vùng 3"],
        "Miền Trung": ["Đà Nẵng", "Huế", "Khánh Hòa", "Bình Định", "Quảng Nam", "Quảng Ngãi", "Gia Lai", "Kon Tum", "Đắk Lắk", "Tây Nguyên", "Bắc Trung Bộ", "Nam Trung Bộ", "Vinh", "Vùng 4", "Vùng 5"],
        "Miền Nam": ["TP.HCM", "Cần Thơ", "Bình Dương", "Đồng Nai", "Long An", "An Giang", "Đồng Tháp", "Bình Phước", "Tây Nam Bộ", "Đông Nam Bộ", "Miền Nam", "Vùng 6", "Vùng 7", "Vùng 8"]
    }

    # DUYỆT QUA TẤT CẢ CÁC NGÀNH ĐÃ SẮP XẾP
    for potential in list_so_sanh:
        target_nganh = potential['nganh']
        filtered = df_uni[df_uni['nhom_nganh'] == target_nganh].copy()
        
        temp_list = []
        for _, row in filtered.iterrows():
            # Lọc khu vực
            vung_truong = str(row.get('vung', '')).strip()
            if khu_vuc != "Tất cả" and vung_truong not in vung_mien_map.get(khu_vuc, []):
                continue
            
            # Lọc khối thi (M01 sẽ được tìm thấy ở ngành Sư phạm)
            khoi_truong = str(row.get('khoi_thi', ''))
            if khoi_thi and khoi_thi != "OTHER" and khoi_thi not in khoi_truong:
                continue

            # Tính điểm và độ khớp
            d25 = float(row.get('diem_chuan2025', 0))
            chenh_lech = tong_diem - d25
            score_weight = 100 if chenh_lech >= 2 else (80 if chenh_lech >= 0 else (60 if chenh_lech >= -2 else 40))
            t_match = (score_weight * 0.5) + (potential['do_phu_hop'] * 0.5) + random.uniform(0.1, 0.9)
            
            temp_list.append({
                "ten_truong": row.get('ten_truong', '').strip(),
                "ten_nganh": row.get('ten_nganh', ''),
                "loai_hinh": row.get('loai_hinh', ' '),
                "vung": vung_truong,
                "d25": d25,
                "total_match": round(min(99.9, t_match), 1),
                "chance": "Cao" if chenh_lech >= 1 else ("Trung bình" if chenh_lech >= -1 else "Thấp")
            })

        # NẾU TÌM THẤY NGÀNH NÀO CÓ TRƯỜNG -> CHỐT LUÔN LÀM NGÀNH CHÍNH
        if len(temp_list) > 0:
            ket_qua = sorted(temp_list, key=lambda x: x['total_match'], reverse=True)[:15]
            nganh_chinh = target_nganh
            match_rate = potential['do_phu_hop']
            break # Dừng lại ngay khi tìm được ngành "khả thi" nhất

    # 4. CHUẨN BỊ DỮ LIỆU TRẢ VỀ
    major_profile = MAJOR_PROFILES.get(nganh_chinh, MAJOR_PROFILES["Mặc định"])
    ly_do = [f"Chỉ số <b>{FEATURE_NAMES[i]}</b> cao rất phù hợp." for i in range(10) if so_thich[i] >= 4 and abs(so_thich[i] - major_profile[i]) <= 1]
    
    result = {
        "nganh_goi_y": nganh_chinh, 
        "tong_diem": round(tong_diem, 2), 
        "danh_sach_truong": ket_qua, 
        "so_sanh_nganh": list_so_sanh[:10], # Chỉ gửi về Top 10 cho bảng so sánh để giao diện không bị dài
        "giai_thich": ly_do[:3] if ly_do else ["Năng lực của bạn rất tiềm năng cho nhóm ngành này."], 
        "chart_data": {"user_profile": so_thich, "major_profile": major_profile}
    }
    
    if username: save_user_history(username, result)
    return jsonify(result)

@app.route('/api/history', methods=['POST'])
def get_history():
    data = request.json
    username = data.get('username')
    users = load_users()
    if username in users: return jsonify({"success": True, "history": users[username].get('history', [])[::-1]})
    return jsonify({"success": False, "history": []})

# --- PHẦN API CHO TRANG DỮ LIỆU ---

@app.route('/api/statistics', methods=['GET'])
def get_statistics():
    try:
        if df_uni.empty: 
            return jsonify({"success": False, "message": "Database rỗng"})
        
        # 1. Thống kê khu vực & ngành thực tế từ CSV
        regions = df_uni['vung'].value_counts().to_dict()
        majors = df_uni['nhom_nganh'].value_counts().head(5).to_dict()
        
        # 2. Xử lý Top điểm chuẩn (Lấy điểm thực tế)
        df_temp = df_uni.copy()
        # Ép kiểu dữ liệu điểm sang số thực để sắp xếp chính xác
        df_temp['diem_num'] = pd.to_numeric(df_temp['diem_chuan2025'], errors='coerce').fillna(0)
        
        # Sắp xếp giảm dần, bỏ qua các trường trùng tên
        df_sorted = df_temp.sort_values(by='diem_num', ascending=False).drop_duplicates(subset=['ten_truong']).head(5)
        
        top_scores = []
        for _, r in df_sorted.iterrows():
            top_scores.append({
                "ten_truong": str(r.get('ten_truong', 'N/A')),
                "nhom_nganh": str(r.get('nhom_nganh', 'N/A')),
                "diem_so_hien_thi": float(r.get('diem_num', 0)) # Tên biến thống nhất
            })

        return jsonify({
            "success": True, 
            "regions": regions, 
            "top_majors": majors, 
            "top_scores": top_scores
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

@app.route('/api/ai-stats', methods=['GET'])
def get_ai_stats():
    # Load metrics thực từ file
    metrics = {"accuracy": 0, "precision": 0, "recall": 0, "f1_score": 0}
    if os.path.exists("model_metrics.json"):
        with open("model_metrics.json", "r") as f:
            metrics = json.load(f)
    
    importances = []
    if rf_model is not None:
        try:
            vals = rf_model.feature_importances_
            for i, v in enumerate(vals):
                importances.append({"feature": FEATURE_NAMES[i], "importance": round(float(v) * 100, 2)})
            importances.sort(key=lambda x: x['importance'], reverse=True)
        except: pass

    return jsonify({"metrics": metrics, "feature_importances": importances})

@app.route('/api/tree-structure', methods=['GET'])
def get_tree_structure():
    if rf_model is not None:
        try:
            from sklearn.tree import export_text
            text = export_text(rf_model.estimators_[0], feature_names=FEATURE_NAMES, max_depth=3)
            return jsonify({"success": True, "tree_text": text})
        except: pass
    return jsonify({"success": False, "tree_text": "Cấu trúc đang được tối ưu..."})


if __name__ == '__main__':
    print("\n--- 🚀 FLASK SERVER ĐANG KHỞI CHẠY TẠI PORT 5000 ---")
    print("--- Nhấn Ctrl + C để dừng server ---")
    
    app.run(debug=True, host='0.0.0.0', port=5000)