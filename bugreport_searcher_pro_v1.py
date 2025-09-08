import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import configparser
import os
import re
from pathlib import Path

class BugReportSearcher:
    def __init__(self, root):
        # 初始化主窗口
        self.root = root
        self.root.title("安卓BugReport关键字搜索工具（增强版）")
        self.root.geometry("1300x750")
        self.root.resizable(True, True)
        
        # 核心数据存储
        self.log_content = []  # 加载的log文件内容
        self.loaded_file_path = ""  # 已加载文件路径
        self.saved_keywords = []  # 保存的常用关键词列表
        
        # 搜索配置变量（先初始化变量，再创建组件）
        self.keyword_var = tk.StringVar()  # 关键词输入变量
        self.logic_var = tk.StringVar(value="or")  # 逻辑关系（默认"或"）
        self.fuzzy_var = tk.BooleanVar(value=True)  # 模糊搜索（默认开启）
        
        # 关键修复：先创建界面组件（包含keyword_combobox），再初始化配置
        self._create_widgets()  # 第一步：创建所有界面组件
        self._init_config()     # 第二步：初始化配置并加载常用关键词

    def _init_config(self):
        """初始化配置文件（创建目录和默认配置）"""
        # 确保配置目录存在
        self.config_dir = Path(os.path.expanduser("~")) / "AppData/Roaming/BugReportSearcher"
        if not self.config_dir.exists():
            self.config_dir.mkdir(parents=True, exist_ok=True)
        
        # 初始化配置文件
        self.config = configparser.ConfigParser()
        self.config_path = self.config_dir / "config.ini"
        if self.config_path.exists():
            self.config.read(self.config_path, encoding="utf-8")
        else:
            # 创建默认配置
            self.config["SavedKeywords"] = {}
            with open(self.config_path, "w", encoding="utf-8") as f:
                self.config.write(f)
        
        # 加载已保存的关键词（此时keyword_combobox已存在）
        self._load_saved_keywords()

    def _load_saved_keywords(self):
        """从配置文件加载常用关键词"""
        self.saved_keywords = []
        if "SavedKeywords" in self.config:
            # 读取所有关键词（按保存顺序）
            for key in sorted(self.config["SavedKeywords"].keys(), key=lambda x: int(x)):
                self.saved_keywords.append(self.config["SavedKeywords"][key])
        # 更新下拉框选项（此时组件已创建，可安全调用）
        self._update_keyword_combobox()

    def _save_keyword(self, keyword):
        """保存关键词到配置文件"""
        if not keyword.strip():
            return False
        
        # 去重检查
        if keyword in self.saved_keywords:
            messagebox.showinfo("提示", f"关键词「{keyword}」已存在，无需重复保存！")
            return False
        
        # 添加到配置
        keyword_count = len(self.saved_keywords)
        self.config["SavedKeywords"][str(keyword_count)] = keyword
        
        # 写入配置文件
        with open(self.config_path, "w", encoding="utf-8") as f:
            self.config.write(f)
        
        # 更新内存数据和界面
        self.saved_keywords.append(keyword)
        self._update_keyword_combobox()
        messagebox.showinfo("成功", f"关键词「{keyword}」已保存为常用搜索词！")
        return True

    def _delete_keyword(self, keyword):
        """从配置文件删除关键词"""
        if not keyword or keyword not in self.saved_keywords:
            return False
        
        # 确认删除
        confirm = messagebox.askyesno("确认删除", f"是否要删除常用关键词「{keyword}」？")
        if not confirm:
            return False
        
        # 重新构建配置（保持索引连续）
        self.config.remove_section("SavedKeywords")
        self.config.add_section("SavedKeywords")
        new_saved = [kw for kw in self.saved_keywords if kw != keyword]
        for idx, kw in enumerate(new_saved):
            self.config["SavedKeywords"][str(idx)] = kw
        
        # 写入配置文件
        with open(self.config_path, "w", encoding="utf-8") as f:
            self.config.write(f)
        
        # 更新内存数据和界面
        self.saved_keywords = new_saved
        self._update_keyword_combobox()
        self.keyword_var.set("")  # 清空输入框
        return True

    def _update_keyword_combobox(self):
        """更新常用关键词下拉框选项"""
        # 此时keyword_combobox已在_create_widgets中创建，可安全访问
        if self.saved_keywords:
            self.keyword_combobox["values"] = self.saved_keywords
            self.keyword_combobox.current(0)  # 默认选中第一个
        else:
            self.keyword_combobox["values"] = []
            self.keyword_combobox.set("暂无保存的关键词")

    def _create_widgets(self):
        """创建所有界面组件并布局（先于配置初始化）"""
        # 1. 顶部文件加载区域
        load_frame = ttk.Frame(self.root, padding="8 5 8 5")
        load_frame.pack(fill=tk.X, anchor=tk.N)
        
        self.load_btn = ttk.Button(load_frame, text="加载Log文件", command=self._load_log_file)
        self.load_btn.pack(side=tk.LEFT, padx=5)
        
        self.file_status = ttk.Label(load_frame, text="未加载文件", foreground="#666")
        self.file_status.pack(side=tk.LEFT, padx=10)

        # 2. 搜索配置区域（包含常用关键词管理）
        config_frame = ttk.Frame(self.root, padding="8 5 8 5", relief=tk.GROOVE, borderwidth=1)
        config_frame.pack(fill=tk.X, anchor=tk.N, pady=2)
        
        # 2.1 常用关键词管理（先创建keyword_combobox）
        keyword_manage_frame = ttk.Frame(config_frame)
        keyword_manage_frame.pack(side=tk.LEFT, padx=5)
        
        ttk.Label(keyword_manage_frame, text="常用关键词：").pack(side=tk.LEFT, padx=2)
        
        # 关键组件：常用关键词下拉框（提前创建，避免后续调用时不存在）
        self.keyword_combobox = ttk.Combobox(
            keyword_manage_frame,
            width=35,
            state="readonly",
            font=("微软雅黑", 10)
        )
        self.keyword_combobox.pack(side=tk.LEFT, padx=2)
        self.keyword_combobox.bind("<<ComboboxSelected>>", self._on_keyword_select)
        
        # 添加/删除按钮
        self.add_keyword_btn = ttk.Button(
            keyword_manage_frame,
            text="添加到常用",
            command=self._on_add_keyword
        )
        self.add_keyword_btn.pack(side=tk.LEFT, padx=2)
        
        self.del_keyword_btn = ttk.Button(
            keyword_manage_frame,
            text="删除选中",
            command=self._on_delete_keyword
        )
        self.del_keyword_btn.pack(side=tk.LEFT, padx=2)

        # 2.2 自定义关键词输入
        custom_keyword_frame = ttk.Frame(config_frame)
        custom_keyword_frame.pack(side=tk.LEFT, padx=10)
        
        ttk.Label(custom_keyword_frame, text="自定义关键词：").pack(side=tk.LEFT, padx=2)
        
        self.keyword_entry = ttk.Entry(
            custom_keyword_frame, 
            textvariable=self.keyword_var, 
            width=40,
            font=("微软雅黑", 10)
        )
        self.keyword_entry.pack(side=tk.LEFT, padx=2)
        self.keyword_entry.insert(0, '"示例：error, "crash, app", ANR"')  # 支持含逗号关键词
        self.keyword_entry.bind("<FocusIn>", lambda e: self._clear_placeholder())

        # 2.3 搜索参数配置
        param_frame = ttk.Frame(config_frame)
        param_frame.pack(side=tk.LEFT, padx=10)
        
        # 逻辑关系选择
        ttk.Label(param_frame, text="逻辑：").pack(side=tk.LEFT, padx=2)
        or_radio = ttk.Radiobutton(param_frame, text="或", variable=self.logic_var, value="or")
        or_radio.pack(side=tk.LEFT, padx=1)
        and_radio = ttk.Radiobutton(param_frame, text="与", variable=self.logic_var, value="and")
        and_radio.pack(side=tk.LEFT, padx=1)

        # 模糊搜索选择
        fuzzy_check = ttk.Checkbutton(param_frame, text="模糊搜索", variable=self.fuzzy_var)
        fuzzy_check.pack(side=tk.LEFT, padx=5)

        # 搜索按钮
        self.search_btn = ttk.Button(
            param_frame, 
            text="开始搜索", 
            command=self._start_search,
            style="Accent.TButton"
        )
        self.search_btn.pack(side=tk.LEFT, padx=5)

        # 3. 结果展示区域
        result_frame = ttk.Frame(self.root, padding="8 5 8 5")
        result_frame.pack(fill=tk.BOTH, expand=True, anchor=tk.N)
        
        # 结果统计标签
        self.result_stats = ttk.Label(result_frame, text="搜索结果展示：（未执行搜索）", foreground="#666")
        self.result_stats.pack(anchor=tk.W, pady=2)
        
        # 滚动条配置
        scrollbar_v = ttk.Scrollbar(result_frame, orient=tk.VERTICAL)
        scrollbar_h = ttk.Scrollbar(result_frame, orient=tk.HORIZONTAL)
        scrollbar_v.pack(side=tk.RIGHT, fill=tk.Y)
        scrollbar_h.pack(side=tk.BOTTOM, fill=tk.X)
        
        # 结果文本框（支持高亮和水平滚动）
        self.result_text = tk.Text(
            result_frame,
            wrap=tk.NONE,  # 禁止自动换行，支持水平滚动
            yscrollcommand=scrollbar_v.set,
            xscrollcommand=scrollbar_h.set,
            font=("Consolas", 10),  # 等宽字体，适合日志展示
            state=tk.DISABLED,      # 只读状态（无需光标）
            bg="#f8f8f8"            # 背景色
        )
        self.result_text.pack(fill=tk.BOTH, expand=True)
        scrollbar_v.config(command=self.result_text.yview)
        scrollbar_h.config(command=self.result_text.xview)
        
        # 设置高亮标签（红色加粗）
        self.result_text.tag_configure(
            "highlight",
            foreground="red",
            font=("Consolas", 10, "bold")
        )

        # 4. 样式配置
        self._configure_styles()

    def _configure_styles(self):
        """配置界面组件样式"""
        style = ttk.Style()
        style.configure("Accent.TButton", foreground="white", background="#2196F3")
        style.map("Accent.TButton", background=[("active", "#1976D2")])
        style.configure("TCombobox", padding=2)

    def _clear_placeholder(self):
        """清除输入框占位提示文本"""
        if self.keyword_entry.get() == '"示例：error, "crash, app", ANR"':
            self.keyword_entry.delete(0, tk.END)

    def _on_keyword_select(self, event):
        """选择常用关键词时填充到输入框"""
        selected = self.keyword_combobox.get()
        if selected and selected != "暂无保存的关键词":
            self.keyword_var.set(selected)

    def _on_add_keyword(self):
        """添加当前输入的关键词到常用列表"""
        current_keyword = self.keyword_var.get().strip()
        if not current_keyword:
            messagebox.showwarning("警告", "请先输入要保存的关键词！")
            return
        self._save_keyword(current_keyword)

    def _on_delete_keyword(self):
        """删除当前选中的常用关键词"""
        selected = self.keyword_combobox.get()
        if not selected or selected == "暂无保存的关键词":
            messagebox.showwarning("警告", "请先选择要删除的常用关键词！")
            return
        self._delete_keyword(selected)

    def _load_log_file(self):
        """加载Log文件功能"""
        file_path = filedialog.askopenfilename(
            title="选择安卓BugReport文件",
            filetypes=[
                ("日志文件", "*.log;*.txt;*.bugreport;*.txt.gz"),  # 支持压缩日志
                ("所有文件", "*.*")
            ],
            initialdir="."
        )
        
        if not file_path:
            return
        
        # 读取文件内容（支持压缩文件）
        try:
            if file_path.endswith(".gz"):
                import gzip
                with gzip.open(file_path, "rt", encoding="utf-8", errors="ignore") as f:
                    self.log_content = f.readlines()
            else:
                with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                    self.log_content = f.readlines()
            
            self.loaded_file_path = file_path
            file_name = os.path.basename(file_path)
            self.file_status.config(
                text=f"已加载：{file_name}（共{len(self.log_content)}行）",
                foreground="#2E7D32"
            )
            
            # 清空之前的结果
            self.result_text.config(state=tk.NORMAL)
            self.result_text.delete(1.0, tk.END)
            self.result_text.config(state=tk.DISABLED)
            self.result_stats.config(text=f"搜索结果展示：（已加载{file_name}，等待搜索）")
            
            messagebox.showinfo("成功", f"文件加载完成！\n文件名：{file_name}\n总行数：{len(self.log_content)}")
        
        except Exception as e:
            messagebox.showerror("错误", f"文件加载失败：{str(e)}")
            self.log_content = []
            self.loaded_file_path = ""
            self.file_status.config(text="未加载文件", foreground="#D32F2F")
            self.result_stats.config(text="搜索结果展示：（文件加载失败）")

    def _process_keywords(self, input_str):
        """处理关键词输入：支持含逗号关键词、去重、统一小写"""
        if not input_str.strip():
            return []
        
        # 步骤1：去除外部可能的双引号（保留内部双引号）
        clean_input = input_str.strip()
        if clean_input.startswith('"') and clean_input.endswith('"'):
            clean_input = clean_input[1:-1]
        
        # 步骤2：按不在双引号内的逗号分割（支持关键词含逗号）
        keyword_parts = re.split(r',(?=(?:[^"]*"[^"]*")*[^"]*$)', clean_input)
        
        # 步骤3：处理每个关键词（去双引号、去空格、去重、统一小写）
        processed = []
        for part in keyword_parts:
            kw = part.strip().strip('"').strip()  # 去除前后空格和双引号
            if kw and kw.lower() not in [p.lower() for p in processed]:
                processed.append(kw)
        
        return processed

    def _match_line(self, line, keywords, logic_type, is_fuzzy):
        """判断单行日志是否匹配搜索条件（支持符号匹配）"""
        line_lower = line.lower()
        kw_lower_list = [kw.lower() for kw in keywords]
        
        # 检查每个关键词的匹配情况
        match_results = []
        for kw_lower in kw_lower_list:
            if is_fuzzy:
                # 模糊搜索：关键词包含在该行中（符号正常匹配）
                match_results.append(kw_lower in line_lower)
            else:
                # 精确搜索：整行内容（去除前后空格）与关键词完全匹配
                match_results.append(line_lower.strip() == kw_lower)
        
        # 根据逻辑关系判断最终结果
        return all(match_results) if logic_type == "and" else any(match_results)

    def _highlight_keywords(self, line, keywords, line_num):
        """在结果文本框中高亮显示关键词（支持符号高亮）"""
        line_lower = line.lower()
        base_offset = len(f"第{line_num}行: ")  # 行号前缀长度
        
        for kw in keywords:
            kw_lower = kw.lower()
            start_pos = 0
            
            # 循环查找所有匹配位置（支持同一行多次匹配）
            while True:
                start_idx = line_lower.find(kw_lower, start_pos)
                if start_idx == -1:
                    break
                
                # 计算文本框中的索引位置
                end_idx = start_idx + len(kw)
                text_start = f"{line_num}.{start_idx + base_offset}"
                text_end = f"{line_num}.{end_idx + base_offset}"
                
                # 添加高亮标签
                self.result_text.tag_add("highlight", text_start, text_end)
                start_pos = end_idx  # 更新下一次搜索起始位置

    def _start_search(self):
        """执行搜索并展示结果"""
        # 检查前置条件
        if not self.log_content:
            messagebox.showwarning("警告", "请先加载Log文件再进行搜索！")
            return
        
        # 处理关键词
        keywords = self._process_keywords(self.keyword_var.get())
        if not keywords:
            messagebox.showwarning("警告", "请输入有效的关键词！\n示例1：\"error, ANR\"\n示例2：\"crash, app, E/AndroidRuntime\"")
            return
        
        # 获取搜索配置
        logic_type = self.logic_var.get()
        is_fuzzy = self.fuzzy_var.get()
        logic_desc = "同时包含" if logic_type == "and" else "包含任意一个"
        fuzzy_desc = "开启" if is_fuzzy else "关闭"
        
        # 清空之前的结果
        self.result_text.config(state=tk.NORMAL)
        self.result_text.delete(1.0, tk.END)
        
        # 执行搜索
        match_count = 0
        for line_idx, line_content in enumerate(self.log_content, 1):
            if self._match_line(line_content, keywords, logic_type, is_fuzzy):
                match_count += 1
                # 格式化显示内容（包含行号）
                display_line = f"第{line_idx}行: {line_content}"
                # 插入到文本框（自动换行处理）
                self.result_text.insert(tk.END, display_line)
                # 高亮当前行的关键词
                self._highlight_keywords(line_content, keywords, match_count)
        
        # 添加搜索统计信息
        stats_info = f"\n\n===== 搜索完成 =====\n" \
                     f"关键词：{', '.join(keywords)}\n" \
                     f"匹配逻辑：{logic_desc}\n" \
                     f"模糊搜索：{fuzzy_desc}\n" \
                     f"匹配结果：共找到 {match_count} 行匹配日志\n" \
                     f"搜索范围：{os.path.basename(self.loaded_file_path)}"
        self.result_text.insert(tk.END, stats_info)
        
        # 更新统计标签和文本框状态
        self.result_text.config(state=tk.DISABLED)
        self.result_stats.config(
            text=f"搜索结果展示：找到 {match_count} 行匹配（关键词：{', '.join(keywords)}）",
            foreground="#D32F2F" if match_count == 0 else "#2E7D32"
        )
        
        # 显示搜索结果提示
        messagebox.showinfo("搜索完成", stats_info)

if __name__ == "__main__":
    # 解决Tkinter高清屏模糊问题
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass
    
    # 启动应用
    root = tk.Tk()
    app = BugReportSearcher(root)
    root.mainloop()
    