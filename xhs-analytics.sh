#!/bin/bash
# 小红书数据分析平台 - 交互式分析工具
# 支持: 趋势研究、爆款拆解、竞品分析、运营复盘

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# 项目目录
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_DIR"

# 检查虚拟环境
activate_venv() {
    if [ -d "venv" ]; then
        source venv/bin/activate
    elif [ -d ".venv" ]; then
        source .venv/bin/activate
    fi
}

# 打印标题
print_header() {
    clear
    echo -e "${CYAN}"
    echo "╔══════════════════════════════════════════════════════════════╗"
    echo "║           小红书数据分析平台 (XHS Analytics)                  ║"
    echo "║                                                              ║"
    echo "║   基于 xiaohongshu-mcp 的内容研究、竞品分析、爆款拆解工具      ║"
    echo "╚══════════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
    echo ""
}

# 打印菜单
print_menu() {
    echo -e "${YELLOW}请选择分析功能:${NC}"
    echo ""
    echo -e "  ${GREEN}1${NC}. 🔍 趋势研究 - 分析关键词的内容趋势、热门标签、竞争情况"
    echo -e "  ${GREEN}2${NC}. 🔥 爆款拆解 - 深度分析爆款标题、内容、标签套路"
    echo -e "  ${GREEN}3${NC}. 👤 竞品分析 - 分析对标账号的内容策略和运营数据"
    echo -e "  ${GREEN}4${NC}. 📊 运营复盘 - 分析账号数据表现和优化方向"
    echo ""
    echo -e "  ${RED}0${NC}. 退出"
    echo ""
}

# 趋势研究
run_trending_research() {
    echo -e "${CYAN}🔍 趋势研究${NC}"
    echo "─────────────────────────────────────────────────────────────"
    
    read -p "请输入研究关键词: " keyword
    if [ -z "$keyword" ]; then
        echo -e "${RED}❌ 关键词不能为空${NC}"
        return 1
    fi
    
    read -p "请输入获取笔记数量 [默认: 50]: " limit
    limit=${limit:-50}
    
    echo ""
    echo -e "${YELLOW}开始分析关键词: '$keyword'，获取 $limit 条笔记...${NC}"
    echo ""
    
    python -m src.workflows.trending_research --keyword "$keyword" --limit "$limit"
    
    echo ""
    echo -e "${GREEN}✅ 趋势研究完成！${NC}"
    
    # 获取最新生成的报告
    latest_report=$(ls -t data/reports/trending_${keyword}_*.md 2>/dev/null | head -1)
    if [ -n "$latest_report" ]; then
        echo -e "${CYAN}📄 报告文件: $latest_report${NC}"
        
        # 询问是否需要 Kimi 分析
        echo ""
        read -p "是否让 Kimi 对分析结果进行深度总结? (y/n) [默认: y]: " analyze
        analyze=${analyze:-y}
        
        if [ "$analyze" = "y" ] || [ "$analyze" = "Y" ]; then
            echo ""
            echo -e "${YELLOW}🤖 正在调用 Kimi 进行深度分析...${NC}"
            echo ""
            
            # 读取报告内容
            report_content=$(cat "$latest_report")
            
            # 构建提示词
            prompt="请对以下小红书趋势分析报告进行深度总结和洞察：

$report_content

请提供以下分析：
1. 核心发现总结（3-5个关键点）
2. 内容趋势洞察（热门话题、标签策略）
3. 竞争格局分析（竞争强度、机会点）
4.  actionable 建议（针对该领域的运营策略）
5. 内容创意方向（基于数据的创作建议）

请用中文回答，结构清晰，有数据支撑。"
            
            # 调用 kimi CLI
            if command -v kimi &> /dev/null; then
                echo "$prompt" | kimi -c "请分析这份小红书趋势报告"
            else
                echo -e "${YELLOW}⚠️  未找到 kimi 命令，请手动复制以下内容到 kimi-cli 分析:${NC}"
                echo ""
                echo "$prompt"
            fi
        fi
    fi
}

# 爆款拆解
run_viral_analysis() {
    echo -e "${CYAN}🔥 爆款拆解${NC}"
    echo "─────────────────────────────────────────────────────────────"
    
    read -p "请输入分析关键词: " keyword
    if [ -z "$keyword" ]; then
        echo -e "${RED}❌ 关键词不能为空${NC}"
        return 1
    fi
    
    read -p "请输入获取笔记数量 [默认: 100]: " limit
    limit=${limit:-100}
    
    echo ""
    echo -e "${YELLOW}开始拆解关键词: '$keyword' 的爆款内容，获取 $limit 条笔记...${NC}"
    echo ""
    
    python -m src.workflows.viral_analysis --keyword "$keyword" --limit "$limit"
    
    echo ""
    echo -e "${GREEN}✅ 爆款拆解完成！${NC}"
    
    # 获取最新生成的报告
    latest_report=$(ls -t data/reports/viral_${keyword}_*.md 2>/dev/null | head -1)
    if [ -n "$latest_report" ]; then
        echo -e "${CYAN}📄 报告文件: $latest_report${NC}"
        
        # 询问是否需要 Kimi 分析
        echo ""
        read -p "是否让 Kimi 对爆款分析进行深度总结? (y/n) [默认: y]: " analyze
        analyze=${analyze:-y}
        
        if [ "$analyze" = "y" ] || [ "$analyze" = "Y" ]; then
            echo ""
            echo -e "${YELLOW}🤖 正在调用 Kimi 进行深度分析...${NC}"
            echo ""
            
            # 读取报告内容
            report_content=$(cat "$latest_report")
            
            # 构建提示词
            prompt="请对以下小红书爆款分析报告进行深度拆解和总结：

$report_content

请提供以下分析：
1. 爆款核心特征总结（标题、内容、标签的共同特点）
2. 爆款等级分布分析（S/A/B/C级爆款的差异）
3. 可复用套路提炼（具体的标题模板、内容结构）
4. 成功因素深度解析（为什么这些内容能成为爆款）
5. 实操建议（如何应用这些套路到自己的内容创作中）

请用中文回答，给出具体的、可执行的策略。"
            
            # 调用 kimi CLI
            if command -v kimi &> /dev/null; then
                echo "$prompt" | kimi -c "请深度拆解这份爆款分析报告"
            else
                echo -e "${YELLOW}⚠️  未找到 kimi 命令，请手动复制以下内容到 kimi-cli 分析:${NC}"
                echo ""
                echo "$prompt"
            fi
        fi
    fi
}

# 竞品分析
run_competitor_analysis() {
    echo -e "${CYAN}👤 竞品分析${NC}"
    echo "─────────────────────────────────────────────────────────────"
    
    echo -e "${YELLOW}提示: 用户ID 和 xsec_token 可以从搜索结果中获取${NC}"
    echo ""
    
    read -p "请输入竞品用户ID: " user_id
    if [ -z "$user_id" ]; then
        echo -e "${RED}❌ 用户ID不能为空${NC}"
        return 1
    fi
    
    read -p "请输入 xsec_token: " xsec_token
    if [ -z "$xsec_token" ]; then
        echo -e "${RED}❌ xsec_token 不能为空${NC}"
        return 1
    fi
    
    read -p "是否获取笔记详情进行深度分析? (y/n) [默认: n]: " details
    details=${details:-n}
    
    if [ "$details" = "y" ] || [ "$details" = "Y" ]; then
        detail_flag="--details"
    else
        detail_flag=""
    fi
    
    echo ""
    echo -e "${YELLOW}开始分析竞品账号: $user_id ...${NC}"
    echo ""
    
    python -m src.workflows.competitor_analysis --user_id "$user_id" --xsec_token "$xsec_token" $detail_flag
    
    echo ""
    echo -e "${GREEN}✅ 竞品分析完成！${NC}"
    
    # 获取最新生成的报告
    latest_report=$(ls -t data/reports/competitor_*_*.md 2>/dev/null | head -1)
    if [ -n "$latest_report" ]; then
        echo -e "${CYAN}📄 报告文件: $latest_report${NC}"
        
        # 询问是否需要 Kimi 分析
        echo ""
        read -p "是否让 Kimi 对竞品分析进行深度总结? (y/n) [默认: y]: " analyze
        analyze=${analyze:-y}
        
        if [ "$analyze" = "y" ] || [ "$analyze" = "Y" ]; then
            echo ""
            echo -e "${YELLOW}🤖 正在调用 Kimi 进行深度分析...${NC}"
            echo ""
            
            # 读取报告内容
            report_content=$(cat "$latest_report")
            
            # 构建提示词
            prompt="请对以下小红书竞品分析报告进行深度分析和总结：

$report_content

请提供以下分析：
1. 竞品账号定位分析（人设、内容定位、目标受众）
2. 内容策略拆解（内容类型、更新频率、爆款特征）
3. 数据表现评估（粉丝增长、互动率、内容质量）
4. 竞争优势分析（核心竞争力、差异化特点）
5. 可借鉴策略（具体可应用到自身账号的策略）
6. 差异化机会点（竞品未覆盖的内容方向）

请用中文回答，给出具体的、可执行的建议。"
            
            # 调用 kimi CLI
            if command -v kimi &> /dev/null; then
                echo "$prompt" | kimi -c "请深度分析这份竞品分析报告"
            else
                echo -e "${YELLOW}⚠️  未找到 kimi 命令，请手动复制以下内容到 kimi-cli 分析:${NC}"
                echo ""
                echo "$prompt"
            fi
        fi
    fi
}

# 运营复盘
run_account_review() {
    echo -e "${CYAN}📊 运营复盘${NC}"
    echo "─────────────────────────────────────────────────────────────"
    
    echo -e "${YELLOW}提示: 用户ID 和 xsec_token 可以从自己的主页或搜索结果中获取${NC}"
    echo ""
    
    read -p "请输入你的用户ID: " user_id
    if [ -z "$user_id" ]; then
        echo -e "${RED}❌ 用户ID不能为空${NC}"
        return 1
    fi
    
    read -p "请输入 xsec_token: " xsec_token
    if [ -z "$xsec_token" ]; then
        echo -e "${RED}❌ xsec_token 不能为空${NC}"
        return 1
    fi
    
    echo ""
    echo -e "${YELLOW}开始分析账号运营数据...${NC}"
    echo ""
    
    python -m src.workflows.account_review --user_id "$user_id" --xsec_token "$xsec_token"
    
    echo ""
    echo -e "${GREEN}✅ 运营复盘完成！${NC}"
    
    # 获取最新生成的报告
    latest_report=$(ls -t data/reports/review_*.md 2>/dev/null | head -1)
    if [ -n "$latest_report" ]; then
        echo -e "${CYAN}📄 报告文件: $latest_report${NC}"
        
        # 询问是否需要 Kimi 分析
        echo ""
        read -p "是否让 Kimi 对运营复盘进行深度总结? (y/n) [默认: y]: " analyze
        analyze=${analyze:-y}
        
        if [ "$analyze" = "y" ] || [ "$analyze" = "Y" ]; then
            echo ""
            echo -e "${YELLOW}🤖 正在调用 Kimi 进行深度分析...${NC}"
            echo ""
            
            # 读取报告内容
            report_content=$(cat "$latest_report")
            
            # 构建提示词
            prompt="请对以下小红书运营复盘报告进行深度分析和建议：

$report_content

请提供以下分析：
1. 账号现状评估（整体表现、优势、问题）
2. 内容策略诊断（哪些内容表现好，为什么）
3. 问题根因分析（低互动、低曝光的原因）
4. 优化优先级（最迫切需要改进的3个点）
5. 具体行动计划（可执行的下一步操作）
6. 长期发展建议（账号成长路径规划）

请用中文回答，给出具体、可执行的建议。"
            
            # 调用 kimi CLI
            if command -v kimi &> /dev/null; then
                echo "$prompt" | kimi -c "请深度分析这份运营复盘报告"
            else
                echo -e "${YELLOW}⚠️  未找到 kimi 命令，请手动复制以下内容到 kimi-cli 分析:${NC}"
                echo ""
                echo "$prompt"
            fi
        fi
    fi
}

# 检查 MCP 服务
check_mcp_service() {
    if ! curl -s http://localhost:18060/mcp > /dev/null 2>&1; then
        echo -e "${RED}❌ MCP 服务未启动${NC}"
        echo ""
        echo -e "请先启动 xiaohongshu-mcp 服务:"
        echo -e "  ${CYAN}docker compose up -d${NC}"
        echo -e "  或"
        echo -e "  ${CYAN}./xiaohongshu-mcp-darwin-arm64${NC}"
        echo ""
        read -p "按回车键继续..."
        return 1
    fi
    return 0
}

# 主循环
main() {
    activate_venv
    
    while true; do
        print_header
        
        # 检查 MCP 服务
        if ! check_mcp_service; then
            continue
        fi
        
        echo -e "${GREEN}✅ MCP 服务运行正常${NC}"
        echo ""
        
        print_menu
        
        read -p "请输入选项 [0-4]: " choice
        
        case $choice in
            1)
                run_trending_research
                echo ""
                read -p "按回车键返回主菜单..."
                ;;
            2)
                run_viral_analysis
                echo ""
                read -p "按回车键返回主菜单..."
                ;;
            3)
                run_competitor_analysis
                echo ""
                read -p "按回车键返回主菜单..."
                ;;
            4)
                run_account_review
                echo ""
                read -p "按回车键返回主菜单..."
                ;;
            0)
                echo ""
                echo -e "${GREEN}感谢使用小红书数据分析平台，再见！${NC}"
                exit 0
                ;;
            *)
                echo -e "${RED}❌ 无效选项，请重新选择${NC}"
                sleep 1
                ;;
        esac
    done
}

# 运行主程序
main
