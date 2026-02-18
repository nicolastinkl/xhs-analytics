"""
趋势研究工作流 - 研究关键词趋势和热门内容
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from collectors.search_collector import SearchCollector
from collectors.note_collector import NoteCollector
from analyzers.trending_analyzer import TrendingAnalyzer
from analyzers.content_analyzer import ContentAnalyzer
from storage.csv_storage import CSVStorage
from storage.json_storage import JSONStorage
from storage.report_generator import ReportGenerator
import argparse


def run_trending_research(keyword: str, limit: int = 50, get_details: bool = False):
    """
    运行趋势研究
    
    Args:
        keyword: 研究关键词
        limit: 获取笔记数量
        get_details: 是否获取详细内容
    """
    print(f"\n{'='*60}")
    print(f"🔍 开始趋势研究: {keyword}")
    print(f"{'='*60}\n")
    
    # 1. 初始化组件
    search_collector = SearchCollector()
    note_collector = NoteCollector()
    trending_analyzer = TrendingAnalyzer()
    content_analyzer = ContentAnalyzer()
    csv_storage = CSVStorage()
    json_storage = JSONStorage()
    report_gen = ReportGenerator()
    
    # 2. 检查登录状态
    if not search_collector.check_login():
        print("❌ 请先登录小红书账号")
        print("运行: ./xiaohongshu-login-darwin-arm64")
        return
    
    # 3. 搜索笔记
    print(f"\n📥 步骤 1: 搜索关键词 '{keyword}'...")
    notes = search_collector.search_notes(keyword, limit=limit)
    
    if not notes:
        print("❌ 未获取到数据，研究结束")
        return
    
    # 4. 保存原始数据
    print(f"\n💾 步骤 2: 保存原始数据...")
    csv_storage.save_notes(notes, f"search_{keyword}_raw")
    
    # 5. 获取详细数据（可选）
    detailed_notes = {}
    if get_details:
        print(f"\n📄 步骤 3: 获取笔记详情...")
        note_ids = search_collector.extract_note_ids(notes)
        details = note_collector.batch_get_notes(note_ids[:20])  # 只获取前20篇详情
        
        for detail in details:
            note_id = detail.get('id') or detail.get('note_id')
            if note_id:
                detailed_notes[note_id] = detail
    
    # 6. 趋势分析
    print(f"\n📊 步骤 4: 趋势分析...")
    # 将笔记数据扁平化以便分析器正确处理
    flat_notes = [csv_storage._flatten_note(note) for note in notes]
    analysis = trending_analyzer.analyze_keyword_trends(flat_notes, keyword)
    
    # 7. 生成内容创意
    print(f"\n💡 步骤 5: 生成内容创意...")
    ideas = trending_analyzer.generate_content_ideas(analysis)
    analysis['内容创意'] = ideas
    
    # 8. 保存分析结果
    print(f"\n💾 步骤 6: 保存分析结果...")
    json_storage.save_analysis_report(analysis, 'trending', keyword)
    
    # 9. 生成 Markdown 报告
    print(f"\n📝 步骤 7: 生成可视化报告...")
    report_path = report_gen.generate_trending_report(analysis, keyword)
    
    # 10. 输出摘要
    print(f"\n{'='*60}")
    print("✅ 趋势研究完成!")
    print(f"{'='*60}")
    print(f"\n📈 核心发现:")
    print(f"  - 样本数量: {analysis.get('基础统计', {}).get('样本数量', 0)} 篇")
    print(f"  - 平均点赞: {analysis.get('基础统计', {}).get('平均点赞', 0)}")
    print(f"  - 爆款数量: {analysis.get('爆款笔记数量', 0)} 篇")
    print(f"  - 爆款率: {analysis.get('爆款率', '0%')}")
    
    print(f"\n🏷️ 热门标签:")
    for tag in analysis.get('热门标签Top15', [])[:5]:
        print(f"  - {tag.get('标签', '')}: {tag.get('出现次数', 0)} 次")
    
    print(f"\n💡 内容创意:")
    for i, idea in enumerate(ideas[:3], 1):
        print(f"  {i}. {idea.get('创意方向', '')}")
    
    print(f"\n📁 报告文件:")
    print(f"  - Markdown: {report_path}")
    print(f"  - 数据目录: data/processed/reports/")
    print()


def main():
    parser = argparse.ArgumentParser(description='小红书趋势研究工具')
    parser.add_argument('--keyword', '-k', required=True, help='研究关键词')
    parser.add_argument('--limit', '-l', type=int, default=50, help='获取笔记数量 (默认: 50)')
    parser.add_argument('--details', '-d', action='store_true', help='是否获取详细内容')
    
    args = parser.parse_args()
    
    run_trending_research(args.keyword, args.limit, args.details)


if __name__ == '__main__':
    main()
