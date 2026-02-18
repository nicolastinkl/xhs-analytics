# 小红书数据分析平台 - 使用指南

## 📋 目录

1. [快速开始](#快速开始)
2. [功能模块详解](#功能模块详解)
3. [命令行使用](#命令行使用)
4. [在 kimi-cli 中使用](#在-kimi-cli-中使用)
5. [数据解读](#数据解读)
6. [常见问题](#常见问题)

---

## 快速开始

### 1. 环境准备

```bash
# 克隆项目后，运行设置脚本
cd xhs-analytics
./scripts/setup.sh

# 或手动安装
pip install -r requirements.txt
```

### 2. 配置 MCP 服务器

```bash
# 添加 xiaohongshu-mcp 到 kimi-cli
kimi mcp add --transport http xiaohongshu-mcp http://localhost:18060/mcp

# 验证配置
kimi mcp list
```

### 3. 启动 MCP 服务

```bash
# Docker 方式（推荐）
docker compose up -d

# 或二进制方式
./xiaohongshu-mcp-darwin-arm64
```

### 4. 首次登录

```bash
# 运行登录工具
./xiaohongshu-login-darwin-arm64

# 按提示扫码登录
```

### 5. 运行分析

```bash
# 趋势研究
python -m src.workflows.trending_research --keyword "极简生活" --limit 50

# 爆款拆解
python -m src.workflows.viral_analysis --keyword "职场穿搭" --limit 100
```

---

## 功能模块详解

### 🔍 趋势研究 (Trending Research)

**用途**: 研究某个关键词的内容趋势、热门话题、竞争情况

**输出**:
- 基础统计数据（样本数、平均互动）
- 内容类型分布
- 热门标签 Top15
- 高互动笔记 Top10
- 趋势洞察
- 内容创意建议

**使用场景**:
- 进入新领域前的市场调研
- 寻找热门话题和标签
- 了解竞争强度

---

### 🔥 爆款拆解 (Viral Analysis)

**用途**: 深度分析爆款内容的特征和成功因素

**输出**:
- 爆款识别和分级（S/A/B/C级）
- 爆款标题套路分析
- 内容结构拆解
- 标签策略分析
- 共同成功因素
- 可复用套路模板

**使用场景**:
- 学习爆款内容的创作技巧
- 提取可复用的标题和内容模板
- 优化自己的内容策略

---

### 👤 竞品分析 (Competitor Analysis)

**用途**: 分析对标账号的运营策略和内容特点

**输出**:
- 账号基础信息
- 粉丝和互动数据
- 内容表现统计
- 内容策略分析
- 可借鉴点总结

**使用场景**:
- 寻找对标账号学习
- 了解竞品的内容策略
- 找到差异化定位机会

---

### 📊 运营复盘 (Account Review)

**用途**: 分析自己的账号运营数据，找出优化方向

**输出**:
- 账号数据总览
- 内容表现分析
- 问题诊断
- 优化建议

**使用场景**:
- 定期复盘账号表现
- 找出内容优化的方向
- 制定下一步运营策略

---

## 命令行使用

### 趋势研究

```bash
python -m src.workflows.trending_research \
    --keyword "关键词" \
    --limit 50 \
    --details

参数说明:
  --keyword, -k    研究关键词 (必填)
  --limit, -l      获取笔记数量 (默认: 50)
  --details, -d    是否获取详细内容 (可选)
```

### 爆款拆解

```bash
python -m src.workflows.viral_analysis \
    --keyword "关键词" \
    --limit 100

参数说明:
  --keyword, -k    分析关键词 (必填)
  --limit, -l      获取笔记数量 (默认: 100)
```

### 竞品分析

```bash
python -m src.workflows.competitor_analysis \
    --user_id "用户ID" \
    --xsec_token "xsec_token" \
    --details

参数说明:
  --user_id, -u      用户ID (必填)
  --xsec_token, -x   xsec_token (必填)
  --details, -d      是否获取笔记详情 (可选)
```

### 运营复盘

```bash
python -m src.workflows.account_review \
    --user_id "你的用户ID" \
    --xsec_token "你的xsec_token"

参数说明:
  --user_id, -u      你的用户ID (必填)
  --xsec_token, -x   xsec_token (必填)
```

### 批量分析

```bash
# 同时运行趋势研究和爆款拆解
./scripts/run_all.sh "关键词" 50
```

---

## 在 kimi-cli 中使用

### 方式一：直接调用工作流

在 kimi-cli 中输入：

```
帮我分析"极简生活"这个关键词的趋势：
1. 使用 trending_research 工作流搜索相关内容
2. 分析热门标签和内容类型
3. 生成内容创意建议
4. 输出 Markdown 报告
```

### 方式二：使用 Python 脚本

```python
# 在 kimi-cli 中运行 Python 代码
import sys
sys.path.insert(0, '/Users/vania/Documents/kimi/xhs-analytics')

from src.workflows.trending_research import run_trending_research

# 运行分析
run_trending_research('极简生活', limit=50)
```

### 方式三：自定义分析流程

```
帮我完成以下分析任务：

1. 搜索"职场穿搭"关键词，获取50篇笔记
2. 识别其中的爆款内容
3. 分析爆款标题的共同特征
4. 提取可复用的标题模板
5. 生成一份爆款标题创作指南
```

---

## 数据解读

### 爆款等级定义

| 等级 | 标准 | 说明 |
|------|------|------|
| S级 | 点赞≥5000 或 总互动≥10000 | 超级爆款，现象级内容 |
| A级 | 点赞≥2000 或 总互动≥5000 | 大爆款，优质内容 |
| B级 | 点赞≥1000 或 总互动≥2000 | 中爆款，表现良好 |
| C级 | 点赞≥500 或 总互动≥1000 | 小爆款，有潜力 |

### 互动率计算

```
收藏点赞比 = 收藏数 / 点赞数
- > 0.5: 高收藏型内容（干货/教程类）
- 0.2-0.5: 平衡型内容
- < 0.2: 高点赞型内容（娱乐/情感类）
```

### 标题套路识别

| 套路类型 | 特征 | 适用场景 |
|----------|------|----------|
| 数字型 | 包含具体数字 | 清单、教程、推荐 |
| 情绪型 | 带有强烈情绪词 | 种草、分享、体验 |
| 疑问型 | 使用疑问词 | 教程、攻略、解答 |
| 对比型 | 前后对比 | 改造、测评、效果 |
| 干货型 | 承诺价值 | 教程、攻略、指南 |

---

## 常见问题

### Q: 如何获取 user_id 和 xsec_token?

A: 从搜索结果或 Feed 列表中获取：

```python
# 搜索后提取
from src.collectors.search_collector import SearchCollector
collector = SearchCollector()
notes = collector.search_notes("关键词", limit=10)
ids = collector.extract_note_ids(notes)

# 获取用户ID
for note in notes:
    user_id = note.get('user', {}).get('user_id')
    xsec_token = note.get('xsec_token')
```

### Q: 分析过程中出现连接错误?

A: 检查以下几点：
1. xiaohongshu-mcp 服务是否已启动
2. MCP 配置中的 URL 是否正确
3. 网络连接是否正常

```bash
# 测试 MCP 连接
curl -X POST http://localhost:18060/mcp \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"initialize","params":{},"id":1}'
```

### Q: 如何导出数据到 Excel?

A: 分析结果会自动保存为 CSV 格式：

```bash
# CSV 文件位置
data/processed/*.csv

# 使用 pandas 读取
import pandas as pd
df = pd.read_csv('data/processed/notes_xxx.csv')
df.to_excel('output.xlsx', index=False)
```

### Q: 如何提高爆款识别准确率?

A: 可以调整 `config/analysis_rules.json` 中的阈值：

```json
{
  "爆款阈值": {
    "点赞": 500,    // 降低阈值
    "收藏": 200,
    "评论": 50
  }
}
```

### Q: 报告中的数据如何更新?

A: 每次运行分析都会生成新的报告文件，文件名为：`{类型}_{标识}_{时间戳}.md`

---

## 最佳实践

### 1. 定期趋势研究

建议每周对核心关键词进行一次趋势研究，及时了解平台热点变化。

### 2. 建立竞品库

收集 5-10 个对标账号，定期进行竞品分析，学习优秀内容策略。

### 3. 爆款内容库

将分析过的爆款内容整理成库，提取可复用的套路和模板。

### 4. 数据驱动决策

基于分析数据制定内容策略，而不是凭感觉创作。

---

## 进阶使用

### 自定义分析规则

编辑 `config/analysis_rules.json`：

```json
{
  "爆款阈值": {
    "点赞": 1000,
    "收藏": 500
  },
  "标题套路模板": {
    "自定义类型": ["特征1", "特征2"]
  }
}
```

### 批量关键词分析

```python
# 创建批量分析脚本
keywords = ['极简生活', '职场穿搭', '家居收纳']

for keyword in keywords:
    run_trending_research(keyword, limit=50)
```

### 定时自动分析

使用 cron 定时任务：

```bash
# 每周一早上9点运行分析
0 9 * * 1 cd /path/to/xhs-analytics && python -m src.workflows.trending_research --keyword "你的关键词" --limit 50
```

---

如有其他问题，请查看项目文档或提交 Issue。
