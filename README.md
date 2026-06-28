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
