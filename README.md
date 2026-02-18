# 小红书数据分析平台 (XHS Analytics)

基于 xiaohongshu-mcp 的小红书内容研究、竞品分析、运营复盘、爆款拆解工具集。

## 🎯 核心功能

| 功能模块 | 说明 |
|---------|------|
| **内容研究** | 关键词搜索、话题趋势分析、内容类型分布 |
| **竞品分析** | 对标账号监控、竞品内容策略分析、差异化定位 |
| **运营复盘** | 账号数据追踪、内容效果分析、发布策略优化 |
| **爆款拆解** | 爆款内容特征分析、标题/文案/标签套路提取 |

## 📁 项目结构

```
xhs-analytics/
├── config/                 # 配置文件
│   ├── mcp.json           # MCP 服务器配置
│   └── analysis_rules.json # 分析规则配置
├── src/
│   ├── collectors/        # 数据抓取模块
│   │   ├── note_collector.py      # 笔记数据抓取
│   │   ├── user_collector.py      # 用户数据抓取
│   │   └── search_collector.py    # 搜索数据抓取
│   ├── analyzers/         # 数据分析模块
│   │   ├── trending_analyzer.py   # 趋势分析
│   │   ├── competitor_analyzer.py # 竞品分析
│   │   ├── content_analyzer.py    # 内容分析
│   │   └──爆款_analyzer.py        # 爆款拆解
│   ├── storage/           # 数据存储模块
│   │   ├── csv_storage.py         # CSV 存储
│   │   └── json_storage.py        # JSON 存储
│   ├── visualizers/       # 可视化模块
│   │   └── report_generator.py    # 报表生成
│   └── workflows/         # 工作流脚本
│       ├── trending_research.py   # 趋势研究工作流
│       ├── competitor_analysis.py # 竞品分析工作流
│       ├── account_review.py      # 运营复盘工作流
│       └──爆款_analysis.py        # 爆款拆解工作流
├── data/                  # 数据目录
│   ├── raw/              # 原始数据
│   ├── processed/        # 处理后数据
│   └── reports/          # 分析报告
├── scripts/              # 辅助脚本
│   ├── setup_mcp.sh     # MCP 配置脚本
│   └── run_analysis.sh  # 分析任务运行脚本
├── tests/                # 测试文件
└── docs/                 # 文档

```

## 🚀 快速开始

### 方式一：交互式 Shell 脚本（推荐）

```bash
# 启动交互式分析工具
./xhs-analytics.sh
```

然后按提示选择功能：
1. 🔍 趋势研究 - 输入关键词和数量，自动分析并生成报告
2. 🔥 爆款拆解 - 深度分析爆款内容的套路
3. 👤 竞品分析 - 分析对标账号策略
4. 📊 运营复盘 - 分析自己账号的数据

分析完成后可选择让 Kimi 进行深度总结！

### 方式二：命令行直接运行

#### 1. 环境准备

```bash
# 安装依赖
pip install -r requirements.txt

# 配置 MCP 服务器
kimi mcp add --transport http xiaohongshu-mcp http://localhost:18060/mcp
```

#### 2. 启动 xiaohongshu-mcp 服务

```bash
# Docker 方式
docker compose up -d

# 或二进制方式
./xiaohongshu-mcp-darwin-arm64
```

#### 3. 运行分析任务

```bash
# 趋势研究
python -m src.workflows.trending_research --keyword "极简生活" --limit 50

# 竞品分析
python -m src.workflows.competitor_analysis --user_id "xxx" --xsec_token "xxx"

# 运营复盘
python -m src.workflows.account_review --user_id "your_id" --xsec_token "your_token"

# 爆款拆解
python -m src.workflows.viral_analysis --keyword "职场穿搭" --limit 30
```

## 📊 分析示例

### 爆款内容特征分析

```python
# 分析结果示例
{
    "标题特征": {
        "平均字数": 15,
        "高频前缀": ["绝了", "救命", "谁懂啊"],
        "常用数字": ["3个", "5个", "10个"],
        "情绪词": ["震惊", "感动", "治愈"]
    },
    "内容结构": {
        "开头套路": "痛点引入/悬念设置",
        "中间结构": "分点论述/故事展开",
        "结尾套路": "互动提问/行动号召"
    },
    "标签策略": {
        "平均标签数": 8,
        "高频标签": ["#职场", "#穿搭", "#OOTD"],
        "标签组合模式": "大流量标签+精准标签+长尾标签"
    }
}
```

## 🔧 配置说明

### MCP 配置 (config/mcp.json)

```json
{
  "mcpServers": {
    "xiaohongshu-mcp": {
      "url": "http://localhost:18060/mcp",
      "description": "小红书数据分析 MCP"
    }
  }
}
```

### 分析规则配置 (config/analysis_rules.json)

```json
{
  "爆款阈值": {
    "点赞": 1000,
    "收藏": 500,
    "评论": 100
  },
  "分析维度": ["标题", "内容", "标签", "互动"],
  "输出格式": ["csv", "json", "markdown"]
}
```

## 📈 输出示例

分析报告将保存在 `data/reports/` 目录：

- `trending_{keyword}_{date}.md` - 趋势分析报告
- `competitor_{user_id}_{date}.md` - 竞品分析报告
- `review_{user_id}_{date}.md` - 运营复盘报告
- `爆款_{keyword}_{date}.md` - 爆款拆解报告

## 📝 使用指南

详见 [docs/usage.md](docs/usage.md)

## ⚠️ 注意事项

1. 首次使用需先运行登录工具保存 Cookie
2. 同一账号不能多网页端同时登录
3. 每天发布/抓取有频率限制（约50次）
4. 遵守小红书平台规则，仅用于学习研究

## 📄 License

MIT License - 仅供学习研究使用
