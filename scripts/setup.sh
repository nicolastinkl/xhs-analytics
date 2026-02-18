#!/bin/bash
# 小红书数据分析平台 - 环境设置脚本

echo "🚀 小红书数据分析平台 - 环境设置"
echo "================================"

# 检查 Python 版本
echo ""
echo "📋 检查 Python 版本..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python 版本: $python_version"

# 创建虚拟环境（如果不存在）
echo ""
echo "📦 创建虚拟环境..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✅ 虚拟环境创建成功"
else
    echo "✅ 虚拟环境已存在"
fi

# 激活虚拟环境
echo ""
echo "🔧 激活虚拟环境..."
source venv/bin/activate

# 安装依赖
echo ""
echo "📥 安装依赖..."
pip install -r requirements.txt

# 创建必要的目录
echo ""
echo "📁 创建数据目录..."
mkdir -p data/{raw,processed,reports}
mkdir -p logs

echo ""
echo "✅ 环境设置完成!"
echo ""
echo "📖 使用说明:"
echo "  1. 启动 xiaohongshu-mcp 服务:"
echo "     docker compose up -d"
echo ""
echo "  2. 运行分析任务:"
echo "     python -m src.workflows.trending_research --keyword '关键词'"
echo "     python -m src.workflows.viral_analysis --keyword '关键词'"
echo "     python -m src.workflows.competitor_analysis --user_id 'xxx' --xsec_token 'xxx'"
echo "     python -m src.workflows.account_review --user_id 'xxx' --xsec_token 'xxx'"
echo ""
