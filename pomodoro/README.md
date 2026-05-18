# 番茄钟 (Pomodoro Timer)

一个简洁的桌面番茄钟软件，基于 Python + Tkinter，无需安装额外依赖。

## 功能

- **三种模式**：专注时间（25分钟）、短休息（5分钟）、长休息（15分钟）
- **可视化进度**：圆形进度条直观显示剩余时间
- **今日统计**：自动记录每天完成的番茄数
- **自定义时长**：点击"设置"可调整各阶段时间
- **声音提醒**：计时结束时播放提示音（Windows）
- **自动切换**：每完成 4 个番茄后自动进入长休息

## 使用方法

### 直接运行（需要 Python）

```bash
cd pomodoro
python pomodoro.py
```

### 打包成 exe（可选）

如果你希望在没有 Python 环境的电脑上运行，可以打包成 exe：

```bash
pip install pyinstaller
pyinstaller --onefile --noconsole --name Pomodoro pomodoro.py
```

打包完成后在 `dist/Pomodoro.exe` 中。

## 文件说明

- `pomodoro.py`：主程序
- `config.json`：用户设置（自动创建）
- `stats.json`：今日统计（自动创建）
