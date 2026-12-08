import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

def init_db():
    conn = sqlite3.connect("chi_tieu.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS giao_dich (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ngay TEXT NOT NULL,
            loai TEXT NOT NULL,
            danh_muc TEXT NOT NULL,
            so_tien REAL NOT NULL,
            ghi_chu TEXT
        )
    """)
    conn.commit()
    conn.close()

class ExpenseApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Ứng Dụng Quản Lý Chi Tiêu Cá Nhân")
        self.root.geometry("820x520")
        self.root.resizable(False, False)

        self.selected_id = None
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        # Tiêu đề
        title_lbl = tk.Label(
            self.root, text="QUẢN LÝ THU CHI CÁ NHÂN",
            font=("Arial", 16, "bold"), fg="#1a5276", pady=10
        )
        title_lbl.pack()

        # Khung nhập liệu
        input_frame = tk.LabelFrame(self.root, text="Thông tin giao dịch", padx=10, pady=10)
        input_frame.pack(fill="x", padx=15, pady=5)

        tk.Label(input_frame, text="Ngày (YYYY-MM-DD):").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.entry_ngay = tk.Entry(input_frame, width=20)
        self.entry_ngay.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.entry_ngay.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(input_frame, text="Loại giao dịch:").grid(row=0, column=2, sticky="w", padx=5, pady=5)
        self.combo_loai = ttk.Combobox(input_frame, values=["Chi tiêu", "Thu nhập"], state="readonly", width=17)
        self.combo_loai.current(0)
        self.combo_loai.grid(row=0, column=3, padx=5, pady=5)

        tk.Label(input_frame, text="Danh mục:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.combo_danh_muc = ttk.Combobox(
            input_frame,
            values=["Ăn uống", "Di chuyển", "Học tập", "Mua sắm", "Giải trí", "Lương/Thưởng", "Khác"],
            width=17
        )
        self.combo_danh_muc.current(0)
        self.combo_danh_muc.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(input_frame, text="Số tiền (VNĐ):").grid(row=1, column=2, sticky="w", padx=5, pady=5)
        self.entry_so_tien = tk.Entry(input_frame, width=20)
        self.entry_so_tien.grid(row=1, column=3, padx=5, pady=5)

        tk.Label(input_frame, text="Ghi chú:").grid(row=2, column=0, sticky="w", padx=5, pady=5)
        self.entry_ghi_chu = tk.Entry(input_frame, width=55)
        self.entry_ghi_chu.grid(row=2, column=1, columnspan=3, sticky="w", padx=5, pady=5)

        # Khung nút chức năng
        btn_frame = tk.Frame(self.root, pady=8)
        btn_frame.pack()

        tk.Button(btn_frame, text="Thêm mới", width=12, bg="#27ae60", fg="white", command=self.add_record).pack(side="left", padx=6)
        tk.Button(btn_frame, text="Cập nhật", width=12, bg="#2980b9", fg="white", command=self.update_record).pack(side="left", padx=6)
        tk.Button(btn_frame, text="Xóa", width=12, bg="#c0392b", fg="white", command=self.delete_record).pack(side="left", padx=6)
        tk.Button(btn_frame, text="Làm mới", width=12, command=self.clear_inputs).pack(side="left", padx=6)

        # Bảng hiển thị dữ liệu (Treeview)
        table_frame = tk.Frame(self.root)
        table_frame.pack(fill="both", expand=True, padx=15, pady=5)

        columns = ("id", "ngay", "loai", "danh_muc", "so_tien", "ghi_chu")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=10)
        
        self.tree.heading("id", text="ID")
        self.tree.heading("ngay", text="Ngày")
        self.tree.heading("loai", text="Loại")
        self.tree.heading("danh_muc", text="Danh mục")
        self.tree.heading("so_tien", text="Số tiền (VNĐ)")
        self.tree.heading("ghi_chu", text="Ghi chú")

        self.tree.column("id", width=40, anchor="center")
        self.tree.column("ngay", width=100, anchor="center")
        self.tree.column("loai", width=90, anchor="center")
        self.tree.column("danh_muc", width=120)
        self.tree.column("so_tien", width=120, anchor="e")
        self.tree.column("ghi_chu", width=280)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.tree.bind("<<TreeviewSelect>>", self.on_row_select)

        self.lbl_summary = tk.Label(self.root, text="", font=("Arial", 11, "bold"), fg="#2c3e50", pady=8)
        self.lbl_summary.pack()

    def load_data(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        conn = sqlite3.connect("chi_tieu.db")
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM giao_dich ORDER BY ngay DESC, id DESC")
        rows = cursor.fetchall()
        conn.close()

        tong_thu = 0
        tong_chi = 0
        for r in rows:
            so_tien_fmt = f"{r[4]:,.0f}"
            self.tree.insert("", "end", values=(r[0], r[1], r[2], r[3], so_tien_fmt, r[5]))
            if r[2] == "Thu nhập":
                tong_thu += r[4]
            else:
                tong_chi += r[4]

        so_du = tong_thu - tong_chi
        self.lbl_summary.config(
            text=f"Tổng thu: {tong_thu:,.0f} đ   |   Tổng chi: {tong_chi:,.0f} đ   |   Số dư: {so_du:,.0f} đ"
        )

    def add_record(self):
        ngay = self.entry_ngay.get().strip()
        loai = self.combo_loai.get()
        danh_muc = self.combo_danh_muc.get().strip()
        so_tien_str = self.entry_so_tien.get().strip()
        ghi_chu = self.entry_ghi_chu.get().strip()

        if not ngay or not danh_muc or not so_tien_str:
            messagebox.showwarning("Thiếu thông tin", "Vui lòng nhập đầy đủ Ngày, Danh mục và Số tiền!")
            return

        try:
            so_tien = float(so_tien_str)
            if so_tien <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Lỗi dữ liệu", "Số tiền phải là một số dương hợp lệ!")
            return

        conn = sqlite3.connect("chi_tieu.db")
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO giao_dich (ngay, loai, danh_muc, so_tien, ghi_chu) VALUES (?, ?, ?, ?, ?)",
            (ngay, loai, danh_muc, so_tien, ghi_chu)
        )
        conn.commit()
        conn.close()

        self.load_data()
        self.clear_inputs()
        messagebox.showinfo("Thành công", "Đã thêm giao dịch mới!")

    def on_row_select(self, event):
        selected = self.tree.selection()
        if not selected:
            return
        values = self.tree.item(selected[0], "values")
        self.selected_id = values[0]

        self.entry_ngay.delete(0, tk.END)
        self.entry_ngay.insert(0, values[1])
        self.combo_loai.set(values[2])
        self.combo_danh_muc.set(values[3])
        self.entry_so_tien.delete(0, tk.END)
        self.entry_so_tien.insert(0, values[4].replace(",", ""))
        self.entry_ghi_chu.delete(0, tk.END)
        self.entry_ghi_chu.insert(0, values[5])

    def update_record(self):
        if not self.selected_id:
            messagebox.showwarning("Chưa chọn dòng", "Vui lòng chọn một giao dịch trong bảng để cập nhật!")
            return

        try:
            so_tien = float(self.entry_so_tien.get().strip())
        except ValueError:
            messagebox.showerror("Lỗi dữ liệu", "Số tiền không hợp lệ!")
            return

        conn = sqlite3.connect("chi_tieu.db")
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE giao_dich
            SET ngay=?, loai=?, danh_muc=?, so_tien=?, ghi_chu=?
            WHERE id=?
        """, (
            self.entry_ngay.get().strip(),
            self.combo_loai.get(),
            self.combo_danh_muc.get().strip(),
            so_tien,
            self.entry_ghi_chu.get().strip(),
            self.selected_id
        ))
        conn.commit()
        conn.close()

        self.load_data()
        self.clear_inputs()
        messagebox.showinfo("Thành công", "Đã cập nhật giao dịch!")

    def delete_record(self):
        if not self.selected_id:
            messagebox.showwarning("Chưa chọn dòng", "Vui lòng chọn một giao dịch trong bảng để xóa!")
            return

        if messagebox.askyesno("Xác nhận", "Bạn có chắc chắn muốn xóa giao dịch này?"):
            conn = sqlite3.connect("chi_tieu.db")
            cursor = conn.cursor()
            cursor.execute("DELETE FROM giao_dich WHERE id=?", (self.selected_id,))
            conn.commit()
            conn.close()

            self.load_data()
            self.clear_inputs()

    def clear_inputs(self):
        self.selected_id = None
        self.entry_ngay.delete(0, tk.END)
        self.entry_ngay.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.combo_loai.current(0)
        self.combo_danh_muc.current(0)
        self.entry_so_tien.delete(0, tk.END)
        self.entry_ghi_chu.delete(0, tk.END)

if __name__ == "__main__":
    init_db()
    root = tk.Tk()
    app = ExpenseApp(root)
    root.mainloop()