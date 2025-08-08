import tkinter as tk
from tkinter import filedialog, messagebox
import os

# 导入 LIV 和 OSA 函数
from liv_analysis import run_liv
from osa_mapping_analysis import run_osa

def select_folder():
    """弹出文件夹选择框"""
    folder = filedialog.askdirectory(title="请选择数据文件夹")
    if folder:
        entry_path.delete(0, tk.END)
        entry_path.insert(0, folder)

def run_liv_analysis():
    """运行 LIV 分析"""
    folder = entry_path.get()
    if not folder or not os.path.exists(folder):
        messagebox.showerror("错误", "请选择有效的文件夹！")
        return

    result_msg = run_liv(folder)  # 调用 LIV 函数
    messagebox.showinfo("LIV 分析结果", result_msg)

def run_osa_analysis():
    """运行 OSA 分析"""
    folder = entry_path.get()
    if not folder or not os.path.exists(folder):
        messagebox.showerror("错误", "请选择有效的文件夹！")
        return

    result_msg = run_osa(folder)  # 调用 OSA 函数
    messagebox.showinfo("OSA 分析结果", result_msg)

# 创建主窗口
app = tk.Tk()
app.title("QD 数据分析工具")
app.geometry("400x200")

# 文件夹路径输入框
label = tk.Label(app, text="请选择数据文件夹：")
label.pack(pady=10)

entry_path = tk.Entry(app, width=50)
entry_path.pack(pady=5)

# 选择文件夹按钮
btn_select = tk.Button(app, text="浏览...", command=select_folder)
btn_select.pack(pady=5)

# 分析按钮
btn_liv = tk.Button(app, text="运行 LIV 分析", command=run_liv_analysis)
btn_liv.pack(pady=5)

btn_osa = tk.Button(app, text="运行 OSA 分析", command=run_osa_analysis)
btn_osa.pack(pady=5)

# 启动 GUI
app.mainloop()