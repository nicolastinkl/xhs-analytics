"""
爆款拆解工作流 - 深度分析爆款内容
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from collectors.search_collector import SearchCollector
from collectors.note_collector import NoteCollector
from analyzers.爆款_analyzer import 爆款Analyzer
from storage.csv_storage import CSVStorage
from storage.json_storage import JSONStorage
from storage.report_generator import ReportGenerator
import argparse


def run_viral_analysis(keyword: str, limit: int = 100):
    """
    运行爆款拆解分析
    
    Args:
        keyword: 分析关键词
        limit: 获取笔记数量
    """
    print(f"\n{'='*60}")
    print(f"🔥 开始爆款拆解分析: {keyword}")
    print(f"{'='*60}\n")
    
    # 1. 初始化组件
    search_collector = SearchCollector()
    note_collector = NoteCollector()
    viral_analyzer = 爆款Analyzer()
    csv_storage = CSVStorage()
    json_storage = JSONStorage()
    report_gen = ReportGenerator()
    
    # 2. 检查登录状态
    if not search_collector.check_login():
        print("❌ 请先登录小红书账号")
        return
    
    # 3. 搜索笔记
    print(f"\n📥 步骤 1: 搜索关键词 '{keyword}'...")
    notes = search_collector.search_notes(keyword, limit=limit)
    
    if not notes:
        print("❌ 未获取到数据，分析结束")
        return
    
    # 4. 提取爆款笔记ID并获取详情
    print(f"\n🔍 步骤 2: 识别爆款笔记...")
    viral_notes = viral_analyzer.identify_viral_notes(notes)
    
    if not viral_notes:
        print("⚠️  未找到爆款笔记，尝试降低阈值...")
        # 降低阈值重新识别
        viral_analyzer.viral_threshold = {'点赞': 500, '收藏': 200, '评论': 50, '总互动': 1000}
        viral_notes = viral_analyzer.identify_viral_notes(notes)
    
    if not viral_notes:
        print("❌ 仍未找到爆款笔记，分析结束")
        return
    
    print(f"✅ 识别到 {len(viral_notes)} 篇爆款")
    
    # 5. 获取爆款详情
    print(f"\n📄 步骤 3: 获取爆款详情...")
    detailed_notes = {}
    
    # 只获取前10篇爆款的详情
    for note in viral_notes[:10]:
        note_id = note.get('id') or note.get('note_id')
        xsec_token = note.get('xsec_token')
        
        if note_id and xsec_token:
            detail = note_collector.get_note_detail(note_id, xsec_token)
            if detail:
                detailed_notes[note_id] = detail
    
    print(f"✅ 获取到 {len(detailed_notes)} 篇详细数据")
    
    # 6. 批量分析爆款
    print(f"\n📊 步骤 4: 深度分析爆款...")
    analysis = viral_analyzer.batch_analyze_viral(notes, detailed_notes)
    
    # 7. 保存分析结果
    print(f"\n💾 步骤 5: 保存分析结果...")
    json_storage.save_analysis_report(analysis, 'viral', keyword)
    
    # 8. 生成 Markdown 报告
    print(f"\n📝 步骤 6: 生成可视化报告...")
    report_path = report_gen.generate_viral_report(analysis, keyword)
    
    # 9. 输出摘要
    print(f"\n{'='*60}")
    print("✅ 爆款拆解完成!")
    print(f"{'='*60}")
    print(f"\n📊 数据概览:")
    print(f"  - 样本总数: {analysis.get('样本总数', 0)} 篇")
    print(f"  - 爆款数量: {analysis.get('爆款数量', 0)} 篇")
    print(f"  - 爆款率: {analysis.get('爆款率', '0%')}")
    
    print(f"\n🏆 爆款等级分布:")
    for level, count in analysis.get('爆款等级分布', {}).items():
        print(f"  - {level}: {count} 篇")
    
    print(f"\n✅ 共同成功因素:")
    for factor in analysis.get('共同成功因素', [])[:5]:
        print(f"  - {factor.get('因素', '')} ({factor.get('出现次数', 0)} 次)")
    
    print(f"\n🎯 可复用套路:")
    for i, pattern in enumerate(analysis.get('可复用套路汇总', [])[:5], 1):
        print(f"  {i}. [{pattern.get('类型', '')}] {pattern.get('模板', '')[:40]}...")
    
    print(f"\n📁 报告文件:")
    print(f"  - Markdown: {report_path}")
    print()


def main():
    parser = argparse.ArgumentParser(description='小红书爆款拆解工具')
    parser.add_argument('--keyword', '-k', required=True, help='分析关键词')
    parser.add_argument('--limit', '-l', type=int, default=100, help='获取笔记数量 (默认: 100)')
    
    args = parser.parse_args()
    
    run_viral_analysis(args.keyword, args.limit)


if __name__ == '__main__':
    main()
