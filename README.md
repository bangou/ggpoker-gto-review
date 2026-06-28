# GGPoker GTO 复盘分析软件

## 环境要求
- Python 3.11+
- Windows 10/11

## 安装

```bash
pip install -r requirements.txt
```

## 运行

```bash
python main.py
```

## 项目结构

```
GTO/
├── main.py               # 应用启动入口
├── requirements.txt       # 依赖清单
├── ui/                   # 界面层（PySide6）
│   ├── main_window.py    # 主界面
│   ├── hand_list.py      # 牌局列表页
│   ├── hand_replay.py    # 单手牌回放页
│   ├── statistics.py     # 统计页
│   └── settings_dialog.py# 手动设置弹窗
├── recognizer/           # 窗口识别层
│   ├── window_manager.py # 窗口连接管理
│   ├── hand_reader.py    # 手牌/动作识别
│   └── models.py         # 识别数据模型
├── data/                 # 数据层
│   ├── database.py       # SQLite 管理
│   └── hand_store.py     # 手牌存取
├── assets/               # 资源
│   ├── icons/
│   └── styles/
└── docs/                 # 文档
    ├── prd-v1.md
    ├── ui-spec-v1.md
    ├── interaction-flow-v1.md
    └── updates/
```
技术栈选择 PySide6，已确认。未来如需跨平台 UI 或 Web 化，UI 层需要重写
写一个脚本，截取 GGPoker 窗口后，用窗口客户区的百分比坐标替代硬编码像素坐标

比如底牌区域不是 (x=800, y=900)，而是 (left=30%, top=70%, width=15%, height=10%)

这个改动不复杂，但能避免后续实机测试时识别全挂。
翻前建议：confidence: high（范围表精确）

常见翻后场景：confidence: medium

未覆盖场景：不生成建议，标记 confidence: low，界面显示"此场景暂无建议"

这样用户知道什么时候该信、什么时候该自己判断。

2. recognizer/models.py 改了但没提

更新记录里写了 HandRecord 加了 pot/suggestions/error_count 字段，但 pot 字段名跟 session_engine.py 里可能已有的字段会冲突——pot 在识别阶段可能已被占用（底池金额）。确认一下两边字段名是否一致。