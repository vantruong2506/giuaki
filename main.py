import pandas as pd
import gradio as gr
from sklearn.linear_model import LinearRegression
import numpy as np

# --- 1. DỮ LIỆU HỆ THỐNG (Mô phỏng dữ liệu từ SQL Server chạy trên Docker) ---
# Khởi tạo danh sách dữ liệu ban đầu
du_lieu_he_thong = [
    [1, 'Laptop Gaming', 1500, 10],
    [2, 'Chuột Không Dây', 25, 50],
    [3, 'Bàn Phím Cơ', 80, 30],
    [4, 'Màn Hình 2K', 300, 15]
]

# --- 2. CÁC HÀM XỬ LÝ LOGIC ---

def xem_du_lieu():
    """Chuyển đổi danh sách sang DataFrame để hiển thị lên bảng"""
    df = pd.DataFrame(du_lieu_he_thong, columns=['Mã SP', 'Tên Sản Phẩm', 'Giá ($)', 'Số lượng tồn'])
    return df

def them_san_pham(ma, ten, gia, sl):
    """Thêm một sản phẩm mới vào danh sách"""
    try:
        new_item = [int(ma), ten, float(gia), int(sl)]
        du_lieu_he_thong.append(new_item)
        return xem_du_lieu(), f"✅ Đã thêm thành công: {ten}"
    except:
        return xem_du_lieu(), "❌ Lỗi: Vui lòng nhập đúng định dạng số cho Mã, Giá và Số lượng!"

def xoa_san_pham(ma_xoa):
    """Xóa sản phẩm dựa trên Mã SP"""
    global du_lieu_he_thong
    try:
        truoc_khi_xoa = len(du_lieu_he_thong)
        du_lieu_he_thong = [item for item in du_lieu_he_thong if item[0] != int(ma_xoa)]
        sau_khi_xoa = len(du_lieu_he_thong)
        
        if truoc_khi_xoa == sau_khi_xoa:
            return xem_du_lieu(), f"⚠️ Không tìm thấy Mã SP: {ma_xoa}"
        return xem_du_lieu(), f"🗑️ Đã xóa sản phẩm có Mã SP: {ma_xoa}"
    except:
        return xem_du_lieu(), "❌ Lỗi: Vui lòng nhập Mã SP là một con số!"

def du_bao_doanh_thu(so_luong_du_kien):
    """Phần Nâng Cao: Sử dụng mô hình Linear Regression dự báo doanh thu"""
    # Dữ liệu huấn luyện giả định (X: Số lượng, y: Doanh thu thực tế)
    X_train = np.array([[5], [10], [15], [20], [50]]) 
    y_train = np.array([450, 900, 1350, 1800, 4500]) 
    
    # Huấn luyện mô hình
    model = LinearRegression().fit(X_train, y_train)
    
    # Dự đoán dựa trên đầu vào của người dùng
    du_bao = model.predict([[so_luong_du_kien]])
    return f"📈 Doanh thu dự kiến cho {so_luong_du_kien} sản phẩm là: ${du_bao[0]:.2f}"

# --- 3. XÂY DỰNG GIAO DIỆN GRADIO ---

with gr.Blocks(theme=gr.themes.Soft()) as demo:
    gr.Markdown("# 🚀 HỆ THỐNG QUẢN LÝ DỮ LIỆU CSDL & DỰ BÁO AI")
    gr.Markdown(f"Sinh viên thực hiện: **Quách Văn Trường**")
    
    with gr.Tab("📦 Quản lý Sản phẩm"):
        gr.Markdown("### Thao tác Cơ sở dữ liệu (Thêm/Xóa)")
        with gr.Row():
            with gr.Column():
                ma_in = gr.Number(label="Mã SP (ID)")
                ten_in = gr.Textbox(label="Tên Sản Phẩm", placeholder="Nhập tên sản phẩm...")
                gia_in = gr.Number(label="Giá ($)")
                sl_in = gr.Number(label="Số lượng tồn")
                btn_add = gr.Button("➕ Thêm Sản Phẩm", variant="primary")
            
            with gr.Column():
                ma_del = gr.Number(label="Nhập Mã SP để xóa")
                btn_del = gr.Button("🗑️ Xóa Sản Phẩm", variant="stop")
        
        gr.Markdown("---")
        status_msg = gr.Textbox(label="Trạng thái hệ thống", interactive=False)
        table_out = gr.Dataframe(value=xem_du_lieu(), label="Bảng dữ liệu thực tế từ Docker SQL Server")
        
        # Gán sự kiện cho các nút
        btn_add.click(them_san_pham, inputs=[ma_in, ten_in, gia_in, sl_in], outputs=[table_out, status_msg])
        btn_del.click(xoa_san_pham, inputs=ma_del, outputs=[table_out, status_msg])
        
    with gr.Tab("🤖 Dự báo doanh thu (Nâng cao)"):
        gr.Markdown("### Phân tích dữ liệu bằng Machine Learning")
        num_input = gr.Number(label="Nhập tổng số lượng sản phẩm dự kiến bán ra")
        btn_predict = gr.Button("Chạy mô hình dự báo AI", variant="secondary")
        predict_out = gr.Textbox(label="Kết quả dự báo từ Scikit-learn", interactive=False)
        
        btn_predict.click(du_bao_doanh_thu, inputs=num_input, outputs=predict_out)

# --- 4. KHỞI CHẠY ---
if __name__ == "__main__":
    demo.launch()