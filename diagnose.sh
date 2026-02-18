#!/bin/bash
# 小红书数据分析平台 - 诊断工具

echo "🔧 小红书数据分析平台 - 诊断工具"
echo "===================================="
echo ""

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m'

cd "$(dirname "$0")"

# 1. 检查 MCP 服务
echo -e "${CYAN}1. 检查 MCP 服务状态...${NC}"
if curl -s http://localhost:18060/mcp > /dev/null 2>&1; then
    echo -e "${GREEN}✅ MCP 服务运行正常${NC}"
else
    echo -e "${RED}❌ MCP 服务未启动${NC}"
    echo "   请运行: docker compose up -d"
    exit 1
fi
echo ""

# 2. 检查登录状态
echo -e "${CYAN}2. 检查小红书登录状态...${NC}"
python3 << 'EOF'
import sys
sys.path.insert(0, 'src')
from collectors.base_collector import BaseCollector

collector = BaseCollector()
is_logged_in = collector.check_login()

if not is_logged_in:
    print("\n⚠️  登录状态检查失败")
    sys.exit(1)
EOF

if [ $? -ne 0 ]; then
    echo ""
    echo -e "${YELLOW}💡 建议操作:${NC}"
    echo "   1. 重新运行登录工具:"
    echo "      ./xiaohongshu-login-darwin-arm64"
    echo "   2. 按提示扫码登录"
    echo "   3. 登录成功后重新运行此诊断工具"
    exit 1
fi
echo ""

# 3. 测试搜索功能
echo -e "${CYAN}3. 测试搜索功能...${NC}"
python3 << 'EOF'
import sys
sys.path.insert(0, 'src')
from collectors.search_collector import SearchCollector

collector = SearchCollector()
notes = collector.search_notes("测试", limit=3)

if len(notes) > 0:
    print(f"✅ 搜索功能正常，获取到 {len(notes)} 条笔记")
    
    # 测试提取ID
    ids = collector.extract_note_ids(notes)
    print(f"✅ 成功提取 {len(ids)} 个有效ID")
    
    if len(ids) > 0:
        print(f"   示例: {ids[0]['note_id'][:20]}...")
else:
    print("❌ 搜索功能异常，未获取到数据")
    sys.exit(1)
EOF

if [ $? -ne 0 ]; then
    echo -e "${RED}❌ 搜索功能测试失败${NC}"
    exit 1
fi
echo ""

# 4. 测试获取详情
echo -e "${CYAN}4. 测试获取笔记详情...${NC}"
python3 << 'EOF'
import sys
sys.path.insert(0, 'src')
from collectors.search_collector import SearchCollector
from collectors.note_collector import NoteCollector

collector = SearchCollector()
notes = collector.search_notes("测试", limit=1)
ids = collector.extract_note_ids(notes)

if len(ids) == 0:
    print("❌ 无法获取有效ID进行测试")
    sys.exit(1)

note_collector = NoteCollector()
note_id = ids[0]['note_id']
xsec_token = ids[0]['xsec_token']

print(f"   测试获取笔记: {note_id[:20]}...")
detail = note_collector.get_note_detail(note_id, xsec_token)

if detail:
    print(f"✅ 成功获取笔记详情")
    print(f"   标题: {detail.get('title', '')[:30]}...")
    print(f"   评论数: {len(detail.get('comments', []))}")
else:
    print("⚠️  获取笔记详情失败，可能是访问限制")
    print("   建议: 等待几分钟后重试，或重新登录")
EOF

echo ""

# 5. 检查数据目录
echo -e "${CYAN}5. 检查数据目录...${NC}"
for dir in data/raw data/processed data/reports; do
    if [ -d "$dir" ]; then
        echo -e "${GREEN}✅ $dir 目录存在${NC}"
    else
        echo -e "${YELLOW}⚠️  $dir 目录不存在，创建中...${NC}"
        mkdir -p "$dir"
    fi
done
echo ""

# 6. 总结
echo "===================================="
echo -e "${GREEN}✅ 诊断完成！${NC}"
echo ""
echo "如果以上检查都通过，说明系统运行正常。"
echo "如果遇到访问限制问题，建议："
echo "   1. 降低请求频率（减少搜索数量、增加间隔）"
echo "   2. 重新登录获取新的 Cookie"
echo "   3. 等待一段时间后再试"
echo "   4. 检查小红书 App 是否能正常访问"
echo ""
