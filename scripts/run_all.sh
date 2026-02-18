#!/bin/bash
# 小红书数据分析平台 - 批量运行分析任务

# 激活虚拟环境
source venv/bin/activate

echo "🚀 批量运行分析任务"
echo "=================="

# 检查参数
if [ $# -lt 1 ]; then
    echo "用法: ./scripts/run_all.sh <关键词> [limit]"
    echo "示例: ./scripts/run_all.sh '极简生活' 50"
    exit 1
fi

KEYWORD=$1
LIMIT=${2:-50}

echo ""
echo "📊 分析关键词: $KEYWORD"
echo "📊 样本数量: $LIMIT"
echo ""

# 1. 趋势研究
echo "🔍 步骤 1: 趋势研究..."
python -m src.workflows.trending_research --keyword "$KEYWORD" --limit $LIMIT

# 2. 爆款拆解
echo ""
echo "🔥 步骤 2: 爆款拆解..."
python -m src.workflows.viral_analysis --keyword "$KEYWORD" --limit $LIMIT

echo ""
echo "✅ 所有分析任务完成!"
echo "📁 报告文件保存在: data/reports/"
