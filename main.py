import tkinter as tk
from tkinter import filedialog, messagebox
import threading
import os

# 定义函数：选择压缩包文件
def select_archive():
    """打开文件对话框，让用户选择压缩包文件"""
    file_path = filedialog.askopenfilename(
        title="选择压缩包",
        filetypes=[("Zip files", "*.zip"), ("All files", "*.*")]
    )
    if file_path:  # 确保用户选择了文件
        archive_path.set(file_path)

# 定义函数：选择视频文件
def select_video():
    """打开文件对话框，让用户选择视频文件"""
    file_path = filedialog.askopenfilename(
        title="选择视频文件",
        filetypes=[("MP4 files", "*.mp4"), ("AVI files", "*.avi"), 
                   ("MOV files", "*.mov"), ("All files", "*.*")]
    )
    if file_path:
        video_path.set(file_path)
        # 自动设置默认输出格式
        if file_path.lower().endswith(".mp4"):
            output_format.set("mp4")
        elif file_path.lower().endswith(".avi"):
            output_format.set("avi")
        elif file_path.lower().endswith(".mov"):
            output_format.set("mov")

# 定义函数：在后台线程中执行文件融合
def fuse_files_thread():
    """启动后台线程执行文件融合操作，避免GUI冻结"""
    # 检查是否已选择必要的文件
    if not archive_path.get() or not video_path.get():
        messagebox.showerror("错误", "请先选择压缩包和视频文件！")
        return
    
    if not output_format.get():
        messagebox.showerror("错误", "请选择输出格式！")
        return
    
    # 禁用融合按钮，防止重复点击
    fuse_button.config(state=tk.DISABLED)
    result_label.config(text="处理中，请稍候...")
    
    # 创建并启动后台线程
    thread = threading.Thread(target=fuse_files_background)
    thread.daemon = True  # 设置为守护线程，主程序退出时自动结束
    thread.start()

# 定义函数：后台文件融合逻辑
def fuse_files_background():
    """在后台线程中执行实际的文件融合操作"""
    archive_path_val = archive_path.get()
    video_path_val = video_path.get()
    format_val = output_format.get()
    
    # 弹出保存对话框
    output_path = filedialog.asksaveasfilename(
        title="保存融合文件",
        defaultextension=f".{format_val}",
        filetypes=[(f"{format_val.upper()} files", f"*.{format_val}"), ("All files", "*.*")]
    )
    
    if not output_path:
        # 用户取消了保存
        root.after(0, lambda: result_label.config(text="操作已取消"))
        root.after(0, lambda: fuse_button.config(state=tk.NORMAL))
        return
    
    try:
        # 使用分块读写处理文件，提高内存效率
        chunk_size = 65536  # 64KB块大小
        
        # 先复制视频数据
        with open(video_path_val, 'rb') as vid_file, open(output_path, 'wb') as out_file:
            while True:
                chunk = vid_file.read(chunk_size)
                if not chunk:
                    break
                out_file.write(chunk)
            
            # 然后附加压缩包数据
            with open(archive_path_val, 'rb') as arc_file:
                while True:
                    chunk = arc_file.read(chunk_size)
                    if not chunk:
                        break
                    out_file.write(chunk)
        
        # 使用after方法安全更新GUI
        root.after(0, lambda: result_label.config(
            text=f"融合成功！文件已保存为 {os.path.basename(output_path)}"
        ))
        root.after(0, lambda: fuse_button.config(state=tk.NORMAL))
        
    except IOError as e:
        root.after(0, lambda: result_label.config(text=f"文件操作错误: {e}"))
        root.after(0, lambda: fuse_button.config(state=tk.NORMAL))
    except Exception as e:
        root.after(0, lambda: result_label.config(text=f"未知错误: {e}"))
        root.after(0, lambda: fuse_button.config(state=tk.NORMAL))

# 创建主窗口
root = tk.Tk()
root.title("视频文件融合工具")  # 设置窗口标题
root.geometry("650x250")   # 调整窗口大小以适应新控件
root.resizable(False, False)

# 使用StringVar变量来存储文件路径
archive_path = tk.StringVar()
video_path = tk.StringVar()
output_format = tk.StringVar(value="mp4")  # 默认输出格式为MP4

# 创建和布局GUI元素
# 压缩包选择部分
tk.Label(root, text="压缩包文件:").grid(row=0, column=0, padx=10, pady=10, sticky="e")
tk.Entry(root, textvariable=archive_path, width=50).grid(row=0, column=1, padx=5, pady=5)
tk.Button(root, text="选择压缩包", command=select_archive, width=12).grid(row=0, column=2, padx=5, pady=5)

# 视频选择部分
tk.Label(root, text="视频文件:").grid(row=1, column=0, padx=10, pady=10, sticky="e")
tk.Entry(root, textvariable=video_path, width=50).grid(row=1, column=1, padx=5, pady=5)
tk.Button(root, text="选择视频", command=select_video, width=12).grid(row=1, column=2, padx=5, pady=5)

# 输出格式选择
format_frame = tk.Frame(root)
format_frame.grid(row=2, column=0, columnspan=3, padx=10, pady=5, sticky="w")

tk.Label(format_frame, text="输出格式:").pack(side=tk.LEFT, padx=(0, 10))
tk.Radiobutton(format_frame, text="MP4", variable=output_format, value="mp4").pack(side=tk.LEFT, padx=5)
tk.Radiobutton(format_frame, text="AVI", variable=output_format, value="avi").pack(side=tk.LEFT, padx=5)
tk.Radiobutton(format_frame, text="MOV", variable=output_format, value="mov").pack(side=tk.LEFT, padx=5)

# 添加提示信息
tip_label = tk.Label(
    root, 
    text="提示: MP4格式兼容性最好，推荐使用",
    fg="gray",
    font=("TkDefaultFont", 9)
)
tip_label.grid(row=3, column=0, columnspan=3, pady=(5, 0))

# 融合按钮
fuse_button = tk.Button(root, text="开始融合", command=fuse_files_thread, width=20, height=2)
fuse_button.grid(row=4, column=1, padx=10, pady=15)

# 结果显示标签
result_label = tk.Label(root, text="请选择压缩包和视频文件，然后点击'开始融合'")
result_label.grid(row=5, column=0, columnspan=3, padx=10, pady=5)

# 启动GUI主循环
root.mainloop()