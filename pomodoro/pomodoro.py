import tkinter as tk
from tkinter import ttk, messagebox
import time
import json
import os
from datetime import datetime
import sys

# Windows sound support
try:
    import winsound
    HAS_WINSOUND = True
except ImportError:
    HAS_WINSOUND = False

CONFIG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")
STATS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "stats.json")

THEMES = {
    "work": {"bg": "#ff6b6b", "fg": "#ffffff", "text": "专注时间"},
    "short_break": {"bg": "#4ecdc4", "fg": "#ffffff", "text": "短休息"},
    "long_break": {"bg": "#45b7d1", "fg": "#ffffff", "text": "长休息"},
}


class PomodoroApp:
    def __init__(self, root):
        self.root = root
        self.root.title("番茄钟")
        self.root.geometry("420x560")
        self.root.resizable(False, False)
        self.root.configure(bg="#2c3e50")

        # Default durations (seconds)
        self.work_duration = 25 * 60
        self.short_break_duration = 5 * 60
        self.long_break_duration = 15 * 60

        self.current_time = self.work_duration
        self.is_running = False
        self.current_mode = "work"
        self.completed_pomodoros = 0
        self.timer_id = None

        self.load_config()
        self.load_stats()
        self.setup_ui()
        self.apply_theme()
        self.update_display()

    def setup_ui(self):
        # Main container
        self.main_frame = tk.Frame(self.root, bg="#2c3e50", padx=20, pady=20)
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        # Title / Mode label
        self.mode_label = tk.Label(
            self.main_frame,
            text="专注时间",
            font=("Microsoft YaHei", 20, "bold"),
            bg="#2c3e50",
            fg="#ecf0f1",
        )
        self.mode_label.pack(pady=(0, 10))

        # Timer circle canvas
        self.canvas_size = 260
        self.canvas = tk.Canvas(
            self.main_frame,
            width=self.canvas_size,
            height=self.canvas_size,
            bg="#2c3e50",
            highlightthickness=0,
        )
        self.canvas.pack(pady=10)

        self.timer_text_id = self.canvas.create_text(
            self.canvas_size // 2,
            self.canvas_size // 2,
            text="25:00",
            font=("Microsoft YaHei", 48, "bold"),
            fill="#ecf0f1",
        )

        # Status text
        self.status_label = tk.Label(
            self.main_frame,
            text="准备开始",
            font=("Microsoft YaHei", 12),
            bg="#2c3e50",
            fg="#bdc3c7",
        )
        self.status_label.pack(pady=(5, 15))

        # Buttons frame
        btn_frame = tk.Frame(self.main_frame, bg="#2c3e50")
        btn_frame.pack(pady=5)

        self.start_btn = tk.Button(
            btn_frame,
            text="▶ 开始",
            font=("Microsoft YaHei", 11),
            bg="#27ae60",
            fg="white",
            activebackground="#2ecc71",
            activeforeground="white",
            bd=0,
            padx=18,
            pady=8,
            cursor="hand2",
            command=self.start_timer,
        )
        self.start_btn.grid(row=0, column=0, padx=5)

        self.pause_btn = tk.Button(
            btn_frame,
            text="⏸ 暂停",
            font=("Microsoft YaHei", 11),
            bg="#f39c12",
            fg="white",
            activebackground="#f1c40f",
            activeforeground="white",
            bd=0,
            padx=18,
            pady=8,
            cursor="hand2",
            command=self.pause_timer,
        )
        self.pause_btn.grid(row=0, column=1, padx=5)

        self.reset_btn = tk.Button(
            btn_frame,
            text="↺ 重置",
            font=("Microsoft YaHei", 11),
            bg="#7f8c8d",
            fg="white",
            activebackground="#95a5a6",
            activeforeground="white",
            bd=0,
            padx=18,
            pady=8,
            cursor="hand2",
            command=self.reset_timer,
        )
        self.reset_btn.grid(row=0, column=2, padx=5)

        self.skip_btn = tk.Button(
            btn_frame,
            text="⏭ 跳过",
            font=("Microsoft YaHei", 11),
            bg="#34495e",
            fg="white",
            activebackground="#465b6e",
            activeforeground="white",
            bd=0,
            padx=18,
            pady=8,
            cursor="hand2",
            command=self.skip_timer,
        )
        self.skip_btn.grid(row=0, column=3, padx=5)

        # Stats
        self.stats_label = tk.Label(
            self.main_frame,
            text="今日完成: 0 个番茄",
            font=("Microsoft YaHei", 13),
            bg="#2c3e50",
            fg="#ecf0f1",
        )
        self.stats_label.pack(pady=(15, 5))

        # Settings toggle
        self.settings_visible = False
        self.toggle_settings_btn = tk.Button(
            self.main_frame,
            text="⚙ 设置",
            font=("Microsoft YaHei", 10),
            bg="#2c3e50",
            fg="#bdc3c7",
            activebackground="#34495e",
            activeforeground="#ecf0f1",
            bd=0,
            cursor="hand2",
            command=self.toggle_settings,
        )
        self.toggle_settings_btn.pack(pady=(5, 0))

        # Settings panel
        self.settings_frame = tk.Frame(self.main_frame, bg="#34495e", padx=15, pady=15)
        # Not packed by default

        tk.Label(
            self.settings_frame,
            text="专注时长 (分钟):",
            font=("Microsoft YaHei", 10),
            bg="#34495e",
            fg="#ecf0f1",
        ).grid(row=0, column=0, sticky=tk.W, pady=3)
        self.work_spin = tk.Spinbox(
            self.settings_frame,
            from_=1,
            to=60,
            width=8,
            font=("Microsoft YaHei", 10),
        )
        self.work_spin.grid(row=0, column=1, padx=5, pady=3)
        self.work_spin.delete(0, tk.END)
        self.work_spin.insert(0, str(self.work_duration // 60))

        tk.Label(
            self.settings_frame,
            text="短休息 (分钟):",
            font=("Microsoft YaHei", 10),
            bg="#34495e",
            fg="#ecf0f1",
        ).grid(row=1, column=0, sticky=tk.W, pady=3)
        self.short_spin = tk.Spinbox(
            self.settings_frame,
            from_=1,
            to=30,
            width=8,
            font=("Microsoft YaHei", 10),
        )
        self.short_spin.grid(row=1, column=1, padx=5, pady=3)
        self.short_spin.delete(0, tk.END)
        self.short_spin.insert(0, str(self.short_break_duration // 60))

        tk.Label(
            self.settings_frame,
            text="长休息 (分钟):",
            font=("Microsoft YaHei", 10),
            bg="#34495e",
            fg="#ecf0f1",
        ).grid(row=2, column=0, sticky=tk.W, pady=3)
        self.long_spin = tk.Spinbox(
            self.settings_frame,
            from_=1,
            to=60,
            width=8,
            font=("Microsoft YaHei", 10),
        )
        self.long_spin.grid(row=2, column=1, padx=5, pady=3)
        self.long_spin.delete(0, tk.END)
        self.long_spin.insert(0, str(self.long_break_duration // 60))

        self.save_settings_btn = tk.Button(
            self.settings_frame,
            text="保存设置",
            font=("Microsoft YaHei", 10),
            bg="#27ae60",
            fg="white",
            bd=0,
            padx=15,
            pady=5,
            cursor="hand2",
            command=self.save_settings,
        )
        self.save_settings_btn.grid(row=3, column=0, columnspan=2, pady=(10, 0))

        self.update_stats_label()

    def draw_progress(self, remaining, total):
        self.canvas.delete("progress")
        cx, cy = self.canvas_size // 2, self.canvas_size // 2
        radius = 110
        width = 10

        # Background circle
        self.canvas.create_oval(
            cx - radius, cy - radius,
            cx + radius, cy + radius,
            outline="#34495e", width=width, tags="progress"
        )

        # Progress arc
        ratio = remaining / total
        extent = ratio * 360
        color = THEMES[self.current_mode]["bg"]

        # tkinter arc starts at 3 o'clock and goes clockwise by default
        # We want it to start at top (12 o'clock) and go clockwise as time decreases
        self.canvas.create_arc(
            cx - radius, cy - radius,
            cx + radius, cy + radius,
            start=90, extent=-extent,
            outline=color, width=width, style="arc", tags="progress"
        )

    def apply_theme(self):
        theme = THEMES[self.current_mode]
        self.mode_label.config(text=theme["text"])
        self.canvas.itemconfig(self.timer_text_id, fill=theme["fg"])

    def update_display(self):
        minutes = self.current_time // 60
        seconds = self.current_time % 60
        text = f"{minutes:02d}:{seconds:02d}"
        self.canvas.itemconfig(self.timer_text_id, text=text)
        self.root.title(f"{text} - {THEMES[self.current_mode]['text']}")

        total = self.get_total_time_for_mode()
        self.draw_progress(self.current_time, total)

    def get_total_time_for_mode(self):
        if self.current_mode == "work":
            return self.work_duration
        elif self.current_mode == "short_break":
            return self.short_break_duration
        else:
            return self.long_break_duration

    def start_timer(self):
        if not self.is_running:
            self.is_running = True
            self.status_label.config(text="进行中...")
            self.tick()

    def pause_timer(self):
        self.is_running = False
        self.status_label.config(text="已暂停")
        if self.timer_id is not None:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None

    def reset_timer(self):
        self.pause_timer()
        self.current_time = self.get_total_time_for_mode()
        self.status_label.config(text="准备开始")
        self.update_display()

    def skip_timer(self):
        self.pause_timer()
        self.finish_mode()

    def tick(self):
        if not self.is_running:
            return
        if self.current_time > 0:
            self.current_time -= 1
            self.update_display()
            self.timer_id = self.root.after(1000, self.tick)
        else:
            self.finish_mode()

    def finish_mode(self):
        self.is_running = False
        self.timer_id = None
        self.play_alarm()

        if self.current_mode == "work":
            self.completed_pomodoros += 1
            self.save_stats()
            self.update_stats_label()
            messagebox.showinfo("番茄钟", "专注时间结束！休息一下吧。")
            # Auto switch to break
            if self.completed_pomodoros % 4 == 0:
                self.switch_mode("long_break")
            else:
                self.switch_mode("short_break")
        else:
            messagebox.showinfo("番茄钟", "休息结束！准备开始新的专注。")
            self.switch_mode("work")

        self.reset_timer()

    def switch_mode(self, mode):
        self.current_mode = mode
        self.current_time = self.get_total_time_for_mode()
        self.apply_theme()
        self.update_display()

    def play_alarm(self):
        if HAS_WINSOUND:
            # Play a cheerful beep sequence
            for freq in [800, 1000, 1200, 1000, 800]:
                winsound.Beep(freq, 200)
        else:
            print("\a", end="")

    def update_stats_label(self):
        self.stats_label.config(text=f"今日完成: {self.completed_pomodoros} 个番茄")

    def toggle_settings(self):
        if self.settings_visible:
            self.settings_frame.pack_forget()
            self.settings_visible = False
            self.toggle_settings_btn.config(text="⚙ 设置")
        else:
            self.settings_frame.pack(fill=tk.X, pady=(10, 0))
            self.settings_visible = True
            self.toggle_settings_btn.config(text="▲ 收起设置")

    def save_settings(self):
        try:
            w = int(self.work_spin.get())
            s = int(self.short_spin.get())
            l = int(self.long_spin.get())
            if w < 1 or s < 1 or l < 1:
                raise ValueError("时间必须大于0")
            self.work_duration = w * 60
            self.short_break_duration = s * 60
            self.long_break_duration = l * 60
            self.save_config()
            self.reset_timer()
            messagebox.showinfo("设置", "设置已保存！")
        except ValueError as e:
            messagebox.showerror("错误", f"输入无效: {e}")

    def load_config(self):
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    cfg = json.load(f)
                self.work_duration = cfg.get("work", 25) * 60
                self.short_break_duration = cfg.get("short", 5) * 60
                self.long_break_duration = cfg.get("long", 15) * 60
            except Exception:
                pass

    def save_config(self):
        cfg = {
            "work": self.work_duration // 60,
            "short": self.short_break_duration // 60,
            "long": self.long_break_duration // 60,
        }
        try:
            with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump(cfg, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存配置失败: {e}")

    def load_stats(self):
        today = datetime.now().strftime("%Y-%m-%d")
        if os.path.exists(STATS_FILE):
            try:
                with open(STATS_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if data.get("date") == today:
                    self.completed_pomodoros = data.get("count", 0)
                else:
                    self.completed_pomodoros = 0
            except Exception:
                self.completed_pomodoros = 0
        else:
            self.completed_pomodoros = 0

    def save_stats(self):
        today = datetime.now().strftime("%Y-%m-%d")
        data = {"date": today, "count": self.completed_pomodoros}
        try:
            with open(STATS_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存统计失败: {e}")


def main():
    root = tk.Tk()
    app = PomodoroApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
