"""
运营复盘工作流 - 分析自己的账号运营数据
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from collectors.user_collector import UserCollector
from collectors.note_collector import NoteCollector
from analyzers.content_analyzer import ContentAnalyzer
from storage.csv_storage import CSVStorage
from storage.json_storage import JSONStorage
from storage.report_generator import ReportGenerator
import argparse
from datetime import datetime


def run_account_review(user_id: str, xsec_token: str):
    """
    运行运营复盘
    
    Args:
        user_id: 自己的用户ID
        xsec_token: 安全token
    """
    print(f"\n{'='*60}")
    print(f"📋 开始运营复盘分析")
    print(f"{'='*60}\n")
    
    # 1. 初始化组件
    user_collector = UserCollector()
    note_collector = NoteCollector()
    content_analyzer = ContentAnalyzer()
    csv_storage = CSVStorage()
    json_storage = JSONStorage()
    report_gen = ReportGenerator()
    
    # 2. 检查登录状态
    if not user_collector.check_login():
        print("❌ 请先登录小红书账号")
        return
    
    # 3. 获取用户主页信息
    print(f"\n📥 步骤 1: 获取账号数据...")
    profile = user_collector.get_user_profile(user_id, xsec_token)
    
    if not profile:
        print("❌ 未获取到账号数据，分析结束")
        return
    
    # 4. 提取统计数据
    user_stats = user_collector.extract_user_stats(profile)
    
    # 5. 获取笔记详情并分析
    print(f"\n📄 步骤 2: 分析笔记数据...")
    notes = profile.get('notes', [])
    
    if not notes:
        print("⚠️  该账号暂无笔记数据")
        return
    
    # 分析每篇笔记
    analyzed_notes = []
    for note in notes:
        analysis = content_analyzer.analyze_note(note)
        analyzed_notes.append({
            'note': note,
            'analysis': analysis
        })
    
    # 6. 生成复盘报告
    print(f"\n📊 步骤 3: 生成复盘报告...")
    
    # 计算关键指标
    total_notes = len(notes)
    total_likes = sum(n.get('likes', 0) for n in notes)
    total_collects = sum(n.get('collected_count', 0) for n in notes)
    
    # 爆款笔记
    viral_notes = [n for n in notes if n.get('likes', 0) >= 1000]
    viral_count = len(viral_notes)
    
    # 优质笔记（点赞>100）
    quality_notes = [n for n in notes if n.get('likes', 0) >= 100]
    quality_count = len(quality_notes)
    
    # 最佳笔记
    best_notes = sorted(notes, key=lambda x: x.get('likes', 0), reverse=True)[:5]
    
    # 内容类型分布
    type_distribution = {}
    for note in notes:
        note_type = note.get('type', 'normal')
        type_distribution[note_type] = type_distribution.get(note_type, 0) + 1
    
    # 生成报告数据
    review_report = {
        '分析时间': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        
        '账号概览': {
            '昵称': user_stats.get('nickname', ''),
            '认证状态': '已认证' if user_stats.get('is_verified') else '未认证',
            '简介': user_stats.get('desc', '')
        },
        
        '数据总览': {
            '粉丝数': user_stats.get('followers', 0),
            '关注数': user_stats.get('following', 0),
            '笔记数': total_notes,
            '获赞与收藏': user_stats.get('likes', 0),
            '粉丝互动率': user_stats.get('followers', 0) and f"{user_stats.get('likes', 0) / user_stats.get('followers', 1):.2%}"
        },
        
        '内容表现': {
            '总点赞': total_likes,
            '总收藏': total_collects,
            '平均点赞': round(total_likes / total_notes, 2) if total_notes > 0 else 0,
            '平均收藏': round(total_collects / total_notes, 2) if total_notes > 0 else 0,
            '爆款笔记数': viral_count,
            '爆款率': f"{viral_count/total_notes*100:.1f}%" if total_notes > 0 else "0%",
            '优质笔记数': quality_count,
            '优质率': f"{quality_count/total_notes*100:.1f}%" if total_notes > 0 else "0%",
            '内容类型分布': type_distribution,
            '最佳笔记': [
                {
                    '标题': n.get('title', '')[:40] + '...' if len(n.get('title', '')) > 40 else n.get('title', ''),
                    '点赞': n.get('likes', 0),
                    '收藏': n.get('collected_count', 0)
                }
                for n in best_notes
            ]
        },
        
        '问题诊断': [],
        '优化建议': []
    }
    
    # 问题诊断
    issues = []
    avg_likes = total_likes / total_notes if total_notes > 0 else 0
    
    if avg_likes < 50:
        issues.append({
            '问题': '平均互动较低',
            '建议': '需要优化内容质量，参考爆款笔记的标题和内容结构'
        })
    
    if viral_count == 0:
        issues.append({
            '问题': '暂无爆款内容',
            '建议': '研究领域内的爆款内容，学习其标题套路和内容策略'
        })
    
    if type_distribution.get('video', 0) == 0 and total_notes > 10:
        issues.append({
            '问题': '缺乏视频内容',
            '建议': '尝试制作视频内容，视频通常比图文有更高的互动率'
        })
    
    review_report['问题诊断'] = issues
    
    # 优化建议
    suggestions = []
    
    # 基于最佳笔记的建议
    if best_notes:
        best_title = best_notes[0].get('title', '')
        suggestions.append(f"最佳表现笔记标题: '{best_title}'，分析其成功因素并复用")
    
    # 基于爆款率的建议
    if viral_count > 0:
        suggestions.append(f"已有 {viral_count} 篇爆款，继续保持类似的内容方向")
    else:
        suggestions.append("建议多发布干货类、教程类内容，这类内容更容易获得收藏")
    
    # 基于内容类型的建议
    if type_distribution.get('normal', 0) > type_distribution.get('video', 0):
        suggestions.append("尝试增加视频内容比例，视频内容通常有更好的曝光")
    
    # 通用建议
    suggestions.append("保持稳定的更新频率，建议每周至少发布 3-5 篇内容")
    suggestions.append("多使用热门标签，参考领域内爆款内容的标签策略")
    suggestions.append("在标题中使用数字、情绪词等吸引点击的元素")
    
    review_report['优化建议'] = suggestions
    
    # 7. 保存分析结果
    print(f"\n💾 步骤 4: 保存分析结果...")
    json_storage.save_analysis_report(review_report, 'review', user_stats.get('nickname', ''))
    
    # 8. 生成 Markdown 报告
    print(f"\n📝 步骤 5: 生成可视化报告...")
    report_path = report_gen.generate_review_report(review_report)
    
    # 9. 输出摘要
    print(f"\n{'='*60}")
    print("✅ 运营复盘完成!")
    print(f"{'='*60}")
    print(f"\n👤 账号概览:")
    print(f"  - 昵称: {review_report['账号概览']['昵称']}")
    print(f"  - 粉丝数: {review_report['数据总览']['粉丝数']:,}")
    print(f"  - 笔记数: {review_report['数据总览']['笔记数']}")
    
    print(f"\n📊 内容表现:")
    print(f"  - 平均点赞: {review_report['内容表现']['平均点赞']}")
    print(f"  - 爆款笔记: {review_report['内容表现']['爆款笔记数']} 篇")
    print(f"  - 爆款率: {review_report['内容表现']['爆款率']}")
    
    print(f"\n⚠️  问题诊断:")
    for issue in review_report['问题诊断'][:3]:
        print(f"  - {issue['问题']}: {issue['建议'][:40]}...")
    
    print(f"\n💡 优化建议:")
    for i, suggestion in enumerate(review_report['优化建议'][:3], 1):
        print(f"  {i}. {suggestion[:50]}...")
    
    print(f"\n📁 报告文件:")
    print(f"  - Markdown: {report_path}")
    print()


def main():
    parser = argparse.ArgumentParser(description='小红书运营复盘工具')
    parser.add_argument('--user_id', '-u', required=True, help='你的用户ID')
    parser.add_argument('--xsec_token', '-x', required=True, help='xsec_token')
    
    args = parser.parse_args()
    
    run_account_review(args.user_id, args.xsec_token)


if __name__ == '__main__':
    main()
