"""
竞品分析工作流 - 分析对标账号策略
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from collectors.user_collector import UserCollector
from collectors.note_collector import NoteCollector
from analyzers.competitor_analyzer import CompetitorAnalyzer
from storage.csv_storage import CSVStorage
from storage.json_storage import JSONStorage
from storage.report_generator import ReportGenerator
import argparse


def run_competitor_analysis(user_id: str, xsec_token: str, get_details: bool = False):
    """
    运行竞品分析
    
    Args:
        user_id: 用户ID
        xsec_token: 安全token
        get_details: 是否获取笔记详情
    """
    print(f"\n{'='*60}")
    print(f"👤 开始竞品分析")
    print(f"{'='*60}\n")
    
    # 1. 初始化组件
    user_collector = UserCollector()
    note_collector = NoteCollector()
    competitor_analyzer = CompetitorAnalyzer()
    csv_storage = CSVStorage()
    json_storage = JSONStorage()
    report_gen = ReportGenerator()
    
    # 2. 检查登录状态
    if not user_collector.check_login():
        print("❌ 请先登录小红书账号")
        return
    
    # 3. 获取用户主页信息
    print(f"\n📥 步骤 1: 获取用户主页信息...")
    profile = user_collector.get_user_profile(user_id, xsec_token)
    
    if not profile:
        print("❌ 未获取到用户数据，分析结束")
        return
    
    # 4. 获取笔记详情（可选）
    detailed_notes = {}
    if get_details:
        print(f"\n📄 步骤 2: 获取笔记详情...")
        notes = profile.get('notes', [])
        note_ids = []
        
        for note in notes[:20]:  # 只获取前20篇
            note_id = note.get('id')
            xsec = note.get('xsec_token')
            if note_id and xsec:
                note_ids.append({'note_id': note_id, 'xsec_token': xsec})
        
        if note_ids:
            details = note_collector.batch_get_notes(note_ids)
            for detail in details:
                note_id = detail.get('id') or detail.get('note_id')
                if note_id:
                    detailed_notes[note_id] = detail
    
    # 5. 竞品分析
    print(f"\n📊 步骤 3: 竞品分析...")
    analysis = competitor_analyzer.analyze_competitor(profile, detailed_notes)
    
    # 6. 保存分析结果
    print(f"\n💾 步骤 4: 保存分析结果...")
    nickname = analysis.get('基础信息', {}).get('昵称', 'unknown')
    json_storage.save_analysis_report(analysis, 'competitor', nickname)
    
    # 7. 生成 Markdown 报告
    print(f"\n📝 步骤 5: 生成可视化报告...")
    report_path = report_gen.generate_competitor_report(analysis)
    
    # 8. 输出摘要
    stats = analysis.get('数据统计', {})
    notes_analysis = analysis.get('笔记分析', {})
    
    print(f"\n{'='*60}")
    print("✅ 竞品分析完成!")
    print(f"{'='*60}")
    print(f"\n👤 账号信息:")
    print(f"  - 昵称: {analysis.get('基础信息', {}).get('昵称', '')}")
    print(f"  - 认证: {analysis.get('基础信息', {}).get('认证状态', '')}")
    
    print(f"\n📊 数据统计:")
    print(f"  - 粉丝数: {stats.get('粉丝数', 0):,}")
    print(f"  - 笔记数: {stats.get('笔记数', 0)}")
    print(f"  - 获赞与收藏: {stats.get('获赞与收藏', 0):,}")
    print(f"  - 粉丝互动率: {stats.get('粉丝互动率', 'N/A')}")
    
    print(f"\n📝 内容表现:")
    print(f"  - 平均点赞: {notes_analysis.get('平均点赞', 0)}")
    print(f"  - 爆款笔记: {notes_analysis.get('爆款笔记数', 0)} 篇")
    print(f"  - 爆款率: {notes_analysis.get('爆款率', '0%')}")
    
    print(f"\n💡 可借鉴点:")
    for item in analysis.get('可借鉴点', [])[:3]:
        print(f"  - {item.get('方面', '')}: {item.get('可借鉴', '')[:50]}...")
    
    print(f"\n📁 报告文件:")
    print(f"  - Markdown: {report_path}")
    print()


def main():
    parser = argparse.ArgumentParser(description='小红书竞品分析工具')
    parser.add_argument('--user_id', '-u', required=True, help='用户ID')
    parser.add_argument('--xsec_token', '-x', required=True, help='xsec_token')
    parser.add_argument('--details', '-d', action='store_true', help='是否获取笔记详情')
    
    args = parser.parse_args()
    
    run_competitor_analysis(args.user_id, args.xsec_token, args.details)


if __name__ == '__main__':
    main()
