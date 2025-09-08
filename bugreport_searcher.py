import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import os

class BugreportSearcher:
    def __init__(self, root):
        self.root = root
        self.root.title("安卓Bugreport日志搜索工具")
        self.root.geometry("1000x700")
        self.root.resizable(True, True)
        
        # 存储日志文件路径
        self.log_file_path = None
        
        # 创建界面组件
        self._create_widgets()

    def _create_widgets(self):
        # 1. 日志文件加载区域
        file_frame = tk.Frame(self.root, padx=10, pady=10)
        file_frame.pack(fill=tk.X)
        
        tk.Label(file_frame, text="日志文件：", font=("Arial", 10)).pack(side=tk.LEFT)
        
        self.file_path_label = tk.Label(
            file_frame, text="未选择文件", font=("Arial", 10), fg="gray", wraplength=600
        )
        self.file_path_label.pack(side=tk.LEFT, padx=10, fill=tk.X, expand=True)
        
        self.load_btn = tk.Button(
            file_frame, text="选择日志文件", command=self._load_log_file, font=("Arial", 10)
        )
        self.load_btn.pack(side=tk.RIGHT, padx=5)

        # 2. 搜索条件设置区域
        search_frame = tk.Frame(self.root, padx=10, pady=5)
        search_frame.pack(fill=tk.X)
        
        # 关键词输入
        tk.Label(search_frame, text="搜索关键词（多个用逗号分隔）：", font=("Arial", 10)).pack(side=tk.LEFT)
        
        self.keyword_entry = tk.Entry(search_frame, font=("Arial", 10), width=50)
        self.keyword_entry.pack(side=tk.LEFT, padx=10, fill=tk.X, expand=True)
        self.keyword_entry.insert(0, "例如：error,crash,ANR")

        # 逻辑关系选择
        self.logic_var = tk.StringVar(value="or")
        logic_frame = tk.Frame(search_frame)
        logic_frame.pack(side=tk.LEFT, padx=10)
        
        tk.Radiobutton(
            logic_frame, text="或（任一关键词）", variable=self.logic_var, value="or", font=("Arial", 10)
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Radiobutton(
            logic_frame, text="与（所有关键词）", variable=self.logic_var, value="and", font=("Arial", 10)
        ).pack(side=tk.LEFT, padx=5)

        # 搜索按钮
        self.search_btn = tk.Button(
            search_frame, text="开始搜索", command=self._start_search, font=("Arial", 10)
        )
        self.search_btn.pack(side=tk.RIGHT, padx=5)

        # 3. 搜索结果显示区域
        result_frame = tk.Frame(self.root, padx=10, pady=10)
        result_frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(result_frame, text="搜索结果：", font=("Arial", 10)).pack(anchor=tk.W)
        
        # 结果显示文本框（带滚动条）
        self.result_text = scrolledtext.ScrolledText(
            result_frame, font=("Arial", 9), wrap=tk.WORD, state=tk.DISABLED
        )
        self.result_text.pack(fill=tk.BOTH, expand=True)

    def _load_log_file(self):
        """加载日志文件（支持.log和.txt格式）"""
        file_path = filedialog.askopenfilename(
            title="选择安卓Bugreport日志文件",
            filetypes=[("日志文件", "*.log *.txt"), ("所有文件", "*.*")],
            initialdir=os.getcwd()
        )
        
        if file_path:
            self.log_file_path = file_path
            # 显示简化的文件路径（避免过长）
            display_path = file_path if len(file_path) < 80 else f"...{file_path[-77:]}"
            self.file_path_label.config(text=display_path, fg="black")
            messagebox.showinfo("成功", f"已加载日志文件：\n{file_path}")

    def _start_search(self):
        """执行日志搜索"""
        # 1. 检查前置条件
        if not self.log_file_path:
            messagebox.showwarning("警告", "请先选择日志文件！")
            return
        
        # 2. 处理关键词
        keyword_input = self.keyword_entry.get().strip()
        if not keyword_input:
            messagebox.showwarning("警告", "请输入搜索关键词！")
            return
        
        # 分割关键词并去重、去空
        keywords = [kw.strip().lower() for kw in keyword_input.split(",") if kw.strip()]
        if not keywords:
            messagebox.showwarning("警告", "请输入有效的搜索关键词！")
            return
        
        # 3. 获取搜索逻辑
        search_logic = self.logic_var.get()

        # 4. 执行搜索
        self.result_text.config(state=tk.NORMAL)
        self.result_text.delete(1.0, tk.END)  # 清空之前的结果
        
        try:
            # 按行读取日志文件（支持大文件，避免内存溢出）
            match_count = 0
            with open(self.log_file_path, "r", encoding="utf-8", errors="ignore") as f:
                for line_num, line in enumerate(f, 1):  # 行号从1开始
                    line_lower = line.lower()
                    match_flag = False

                    # 判断是否匹配关键词
                    if search_logic == "or":
                        # 或逻辑：只要有一个关键词匹配
                        if any(kw in line_lower for kw in keywords):
                            match_flag = True
                    else:
                        # 与逻辑：所有关键词都匹配
                        if all(kw in line_lower for kw in keywords):
                            match_flag = True

                    # 匹配成功则添加到结果
                    if match_flag:
                        match_count += 1
                        result_line = f"【行{line_num}】 {line}"
                        self.result_text.insert(tk.END, result_line)
                        # 每100行自动滚动到底部
                        if match_count % 100 == 0:
                            self.result_text.see(tk.END)
                            self.root.update_idletasks()

            # 添加搜索统计信息
            stats = f"\n\n================ 搜索完成 ================\n" \
                    f"日志文件：{self.log_file_path}\n" \
                    f"搜索关键词：{', '.join(keywords)}\n" \
                    f"搜索逻辑：{'或' if search_logic == 'or' else '与'}\n" \
                    f"匹配结果总数：{match_count} 条\n" \
                    f"==========================================\n"
            self.result_text.insert(tk.END, stats)
            self.result_text.see(tk.END)  # 滚动到最后

        except Exception as e:
            error_msg = f"搜索过程中发生错误：{str(e)}"
            self.result_text.insert(tk.END, error_msg)
            messagebox.showerror("错误", error_msg)
        finally:
            self.result_text.config(state=tk.DISABLED)

if __name__ == "__main__":
    root = tk.Tk()
    app = BugreportSearcher(root)
    root.mainloop()
