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
    echo -e "  ${GREEN}5${NC}. 🎯 完整分析 - 趋势分析+深度挖掘+智能总结（推荐）"
    echo ""
    echo -e "  ${RED}0${NC}. 退出"
    echo ""
}

# 生成 Kimi 分析提示词文件
generate_kimi_prompt_file() {
    local report_file="$1"
    local analysis_type="$2"
    local output_file="$3"
    
    local report_content=$(cat "$report_file")
    
    case "$analysis_type" in
        trending)
            cat > "$output_file" << EOF
请对以下小红书趋势分析报告进行深度总结和洞察：

$report_content

请提供以下分析：
1. 核心发现总结（3-5个关键点）
2. 内容趋势洞察（热门话题、标签策略）
3. 竞争格局分析（竞争强度、机会点）
4. actionable 建议（针对该领域的运营策略）
5. 内容创意方向（基于数据的创作建议）

请用中文回答，结构清晰，有数据支撑。
EOF
            ;;
        viral)
            cat > "$output_file" << EOF
请对以下小红书爆款分析报告进行深度拆解和总结：

$report_content

请提供以下分析：
1. 爆款核心特征总结（标题、内容、标签的共同特点）
2. 爆款等级分布分析（S/A/B/C级爆款的差异）
3. 可复用套路提炼（具体的标题模板、内容结构）
4. 成功因素深度解析（为什么这些内容能成为爆款）
5. 实操建议（如何应用这些套路到自己的内容创作中）

请用中文回答，给出具体的、可执行的策略。
EOF
            ;;
        competitor)
            cat > "$output_file" << EOF
请对以下小红书竞品分析报告进行深度分析和总结：

$report_content

请提供以下分析：
1. 竞品账号定位分析（人设、内容定位、目标受众）
2. 内容策略拆解（内容类型、更新频率、爆款特征）
3. 数据表现评估（粉丝增长、互动率、内容质量）
4. 竞争优势分析（核心竞争力、差异化特点）
5. 可借鉴策略（具体可应用到自身账号的策略）
6. 差异化机会点（竞品未覆盖的内容方向）

请用中文回答，给出具体的、可执行的建议。
EOF
            ;;
        review)
            cat > "$output_file" << EOF
请对以下小红书运营复盘报告进行深度分析和建议：

$report_content

请提供以下分析：
1. 账号现状评估（整体表现、优势、问题）
2. 内容策略诊断（哪些内容表现好，为什么）
3. 问题根因分析（低互动、低曝光的原因）
4. 优化优先级（最迫切需要改进的3个点）
5. 具体行动计划（可执行的下一步操作）
6. 长期发展建议（账号成长路径规划）

请用中文回答，给出具体、可执行的建议。
EOF
            ;;
    esac
}

# 调用 Kimi 分析 - 使用文件方式
run_kimi_analysis() {
    local prompt_file="$1"
    local report_file="$2"
    local analysis_type="$3"
    
    echo -e "${YELLOW}🤖 正在准备 Kimi 深度分析...${NC}"
    echo ""
    
    # 检查 kimi 命令是否存在
    if ! command -v kimi &> /dev/null; then
        echo -e "${RED}❌ 未找到 kimi 命令${NC}"
        echo -e "${YELLOW}提示: 请确保 kimi-cli 已安装并在 PATH 中${NC}"
        return 1
    fi
    
    # 生成提示词文件
    local kimi_prompt_file="${PROJECT_DIR}/data/kimi_prompt_$(date +%Y%m%d_%H%M%S).txt"
    generate_kimi_prompt_file "$report_file" "$analysis_type" "$kimi_prompt_file"
    
    echo -e "${CYAN}📄 已生成 Kimi 分析提示词文件: $kimi_prompt_file${NC}"
    echo ""
    
    # 提供多种调用方式
    echo -e "${YELLOW}请选择调用 Kimi 的方式:${NC}"
    echo ""
    echo -e "  ${GREEN}1${NC}. 自动在新终端窗口打开 Kimi 并加载提示词 (推荐)"
    echo -e "  ${GREEN}2${NC}. 显示提示词内容，手动复制到 Kimi"
    echo -e "  ${GREEN}3${NC}. 使用 'kimi -c' 命令直接分析 (可能不稳定)"
    echo -e "  ${RED}0${NC}. 跳过 Kimi 分析"
    echo ""
    
    read -p "请选择 [0-3]: " kimi_choice
    
    case "$kimi_choice" in
        1)
            # 尝试在新终端打开
            echo -e "${CYAN}正在尝试在新终端打开 Kimi...${NC}"
            
            if command -v osascript &> /dev/null; then
                # macOS - 使用 AppleScript
                osascript << EOF
                    tell application "Terminal"
                        do script "cd '${PROJECT_DIR}'; cat '${kimi_prompt_file}' | kimi"
                        activate
                    end tell
EOF
                echo -e "${GREEN}✅ 已在新的 Terminal 窗口中打开 Kimi${NC}"
            elif command -v gnome-terminal &> /dev/null; then
                # Linux - GNOME Terminal
                gnome-terminal -- bash -c "cd '${PROJECT_DIR}'; cat '${kimi_prompt_file}' | kimi; exec bash"
                echo -e "${GREEN}✅ 已在新的终端窗口中打开 Kimi${NC}"
            elif command -v xterm &> /dev/null; then
                # Linux - xterm
                xterm -e "cd '${PROJECT_DIR}'; cat '${kimi_prompt_file}' | kimi" &
                echo -e "${GREEN}✅ 已在新的终端窗口中打开 Kimi${NC}"
            else
                echo -e "${YELLOW}⚠️ 无法自动打开新终端，请手动复制提示词文件内容到 Kimi${NC}"
                echo -e "提示词文件位置: ${CYAN}$kimi_prompt_file${NC}"
                echo ""
                read -p "按回车键查看提示词内容..."
                cat "$kimi_prompt_file"
            fi
            ;;
        2)
            # 显示提示词内容
            echo ""
            echo -e "${CYAN}═══════════════════════════════════════════════════════════════${NC}"
            echo -e "${YELLOW}请复制以下内容，然后在终端运行 'kimi' 命令后粘贴:${NC}"
            echo -e "${CYAN}═══════════════════════════════════════════════════════════════${NC}"
            echo ""
            cat "$kimi_prompt_file"
            echo ""
            echo -e "${CYAN}═══════════════════════════════════════════════════════════════${NC}"
            echo ""
            echo -e "${GREEN}提示: 提示词文件已保存到: $kimi_prompt_file${NC}"
            ;;
        3)
            # 直接使用 kimi -c (可能不稳定)
            echo -e "${CYAN}正在调用 Kimi 直接分析...${NC}"
            echo ""
            
            # 尝试使用 script 命令创建伪终端
            if command -v script &> /dev/null; then
                # 使用 expect 或 script 来模拟终端
                local analysis_result="${PROJECT_DIR}/data/kimi_analysis_$(date +%Y%m%d_%H%M%S).md"
                
                # 创建临时脚本
                local temp_script=$(mktemp)
                cat > "$temp_script" << 'INNERSCRIPT'
#!/bin/bash
kimi -c "请分析这份小红书报告" < "$1" > "$2" 2>&1
INNERSCRIPT
                chmod +x "$temp_script"
                
                # 使用 script 运行
                script -q /dev/null "$temp_script" "$kimi_prompt_file" "$analysis_result" 2>/dev/null || true
                
                # 清理
                rm -f "$temp_script"
                
                if [ -f "$analysis_result" ] && [ -s "$analysis_result" ]; then
                    echo -e "${GREEN}✅ Kimi 分析完成！${NC}"
                    echo -e "${CYAN}📄 分析结果已保存: $analysis_result${NC}"
                    echo ""
                    read -p "是否查看分析结果? (y/n): " view_result
                    if [ "$view_result" = "y" ] || [ "$view_result" = "Y" ]; then
                        cat "$analysis_result"
                    fi
                else
                    echo -e "${YELLOW}⚠️  自动分析可能未完成，请使用方式 1 或 2${NC}"
                fi
            else
                echo -e "${RED}❌ 当前环境不支持直接调用，请使用方式 1 或 2${NC}"
            fi
            ;;
        0)
            echo -e "${YELLOW}已跳过 Kimi 分析${NC}"
            echo -e "提示词文件已保存: ${CYAN}$kimi_prompt_file${NC}"
            ;;
        *)
            echo -e "${RED}❌ 无效选项${NC}"
            echo -e "提示词文件已保存: ${CYAN}$kimi_prompt_file${NC}"
            ;;
    esac
    
    echo ""
    read -p "按回车键继续..."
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
            run_kimi_analysis "" "$latest_report" "trending"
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
            run_kimi_analysis "" "$latest_report" "viral"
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
            run_kimi_analysis "" "$latest_report" "competitor"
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
            run_kimi_analysis "" "$latest_report" "review"
        fi
    fi
}

# 完整分析工作流
run_complete_analysis_workflow() {
    echo -e "${CYAN}🎯 完整分析工作流${NC}"
    echo "─────────────────────────────────────────────────────────────"
    echo -e "${YELLOW}此功能将一键完成完整分析流程：${NC}"
    echo "  1️⃣  趋势分析 - 获取关键词的内容趋势、热门标签"
    echo "  2️⃣  筛选 Top N 高互动笔记"
    echo "  3️⃣  深度挖掘 - 获取笔记详情和评论"
    echo "  4️⃣  智能汇总 - 生成完整洞察报告"
    echo ""
    
    read -p "请输入分析关键词: " keyword
    if [ -z "$keyword" ]; then
        echo -e "${RED}❌ 关键词不能为空${NC}"
        return 1
    fi
    
    read -p "搜索笔记数量 [默认: 50]: " search_limit
    search_limit=${search_limit:-50}
    
    read -p "深度分析Top N篇 [默认: 10]: " top_n
    top_n=${top_n:-10}
    
    read -p "每篇加载评论数量 [默认: 50]: " comment_limit
    comment_limit=${comment_limit:-50}
    
    echo ""
    echo -e "${YELLOW}开始完整分析流程...${NC}"
    echo -e "${CYAN}  关键词: $keyword${NC}"
    echo -e "${CYAN}  搜索样本: $search_limit 篇${NC}"
    echo -e "${CYAN}  深度分析: Top $top_n 篇${NC}"
    echo -e "${CYAN}  评论数量: $comment_limit 条/篇${NC}"
    echo ""
    
    python -m src.workflows.complete_analysis \
        --keyword "$keyword" \
        --search-limit "$search_limit" \
        --top "$top_n" \
        --comment-limit "$comment_limit"
    
    echo ""
    echo -e "${GREEN}✅ 完整分析流程结束！${NC}"
    
    # 获取最新生成的报告
    latest_report=$(ls -t data/reports/complete_analysis_${keyword}_*.md 2>/dev/null | head -1)
    if [ -n "$latest_report" ]; then
        echo -e "${CYAN}📄 报告文件: $latest_report${NC}"
        
        # 询问是否需要 Kimi 分析
        echo ""
        read -p "是否让 Kimi 对完整分析结果进行战略总结? (y/n) [默认: y]: " analyze
        analyze=${analyze:-y}
        
        if [ "$analyze" = "y" ] || [ "$analyze" = "Y" ]; then
            # 生成完整分析的 Kimi 提示词
            kimi_prompt_file="${PROJECT_DIR}/data/kimi_prompt_complete_$(date +%Y%m%d_%H%M%S).txt"
            
            report_content=$(cat "$latest_report")
            
            cat > "$kimi_prompt_file" << EOF
请对以下小红书完整分析报告进行深度战略分析和洞察提取：

$report_content

这是一份基于趋势分析+深度挖掘的完整报告，请提供以下战略分析：

## 一、市场机会分析
1. 这个关键词领域的内容饱和度如何？
2. 存在哪些蓝海机会（未被充分覆盖的内容方向）？
3. 竞争格局分析（头部、腰部、尾部账号分布）

## 二、用户洞察
1. 目标用户画像分析（从评论中提取）
2. 用户核心痛点和需求优先级
3. 用户决策路径和影响因素
4. 未被满足的需求有哪些？

## 三、内容策略建议
1. 什么样的内容最容易成为爆款？（基于Top笔记分析）
2. 标题创作的黄金公式
3. 内容结构的最佳实践
4. 标签策略建议
5. 发布时机和频率建议

## 四、互动运营策略
1. 如何引发更多评论互动？
2. 如何处理负面评论？
3. 如何引导用户产生UGC？

## 五、差异化定位建议
1. 与现有热门内容的差异化机会
2. 独特的价值主张建议
3. 人设定位建议

## 六、行动计划
请给出具体的、可执行的行动计划：
- 第1周：...
- 第2-4周：...
- 第2-3个月：...

请用中文回答，给出具体的、数据支撑的建议。
EOF
            
            echo -e "${CYAN}📄 已生成 Kimi 战略分析提示词文件: $kimi_prompt_file${NC}"
            
            # 调用 Kimi 分析
            run_kimi_analysis "$kimi_prompt_file" "$latest_report" "complete"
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
        
        read -p "请输入选项 [0-5]: " choice
        
        case $choice in
            1)
                run_trending_research
                ;;
            2)
                run_viral_analysis
                ;;
            3)
                run_competitor_analysis
                ;;
            4)
                run_account_review
                ;;
            5)
                run_complete_analysis_workflow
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
