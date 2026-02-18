"""
深度分析工作流 - 对高互动笔记进行深度挖掘
支持：内容分析、评论挖掘、情感分析、观点提取
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from collectors.search_collector import SearchCollector
from collectors.note_collector import NoteCollector
from analyzers.content_analyzer import ContentAnalyzer
from storage.csv_storage import CSVStorage
from storage.json_storage import JSONStorage
from storage.report_generator import ReportGenerator
import argparse
import json
from collections import Counter
from typing import List, Dict, Any


class DeepAnalyzer:
    """深度分析器 - 分析笔记内容和评论"""
    
    def __init__(self):
        self.content_analyzer = ContentAnalyzer()
    
    def analyze_content(self, note_detail: Dict[str, Any]) -> Dict[str, Any]:
        """分析笔记内容"""
        title = note_detail.get('title', '')
        desc = note_detail.get('desc', '')
        
        return {
            '标题分析': self.content_analyzer.analyze_title(title),
            '内容分析': self.content_analyzer.analyze_content(desc),
            '标签分析': self.content_analyzer.analyze_tags(
                [t.get('name', '') for t in note_detail.get('tag_list', [])]
            ),
            '互动分析': self.content_analyzer.analyze_interaction({
                'likes': note_detail.get('interact_info', {}).get('liked_count', 0),
                'collects': note_detail.get('interact_info', {}).get('collected_count', 0),
                'comments': note_detail.get('interact_info', {}).get('comment_count', 0)
            })
        }
    
    def analyze_comments(self, comments: List[Dict[str, Any]]) -> Dict[str, Any]:
        """分析评论数据"""
        if not comments:
            return {'error': '无评论数据'}
        
        # 基础统计
        total_comments = len(comments)
        total_likes = sum(c.get('like_count', 0) for c in comments)
        
        # 提取热门评论（点赞数前10）
        top_comments = sorted(
            comments,
            key=lambda x: x.get('like_count', 0),
            reverse=True
        )[:10]
        
        # 评论内容分析
        comment_texts = [c.get('content', '') for c in comments]
        
        # 简单情感分析（基于关键词）
        positive_words = ['好', '棒', '赞', '喜欢', '感谢', '有用', '干货', '收藏']
        negative_words = ['差', '坑', '骗', '失望', '没用', '垃圾', '踩雷']
        
        sentiment_counts = {'positive': 0, 'neutral': 0, 'negative': 0}
        
        for text in comment_texts:
            pos_count = sum(1 for w in positive_words if w in text)
            neg_count = sum(1 for w in negative_words if w in text)
            
            if pos_count > neg_count:
                sentiment_counts['positive'] += 1
            elif neg_count > pos_count:
                sentiment_counts['negative'] += 1
            else:
                sentiment_counts['neutral'] += 1
        
        # 提取高频词
        all_text = ' '.join(comment_texts)
        import jieba
        words = list(jieba.cut(all_text))
        # 过滤停用词和短词
        stop_words = {'的', '了', '是', '我', '有', '和', '就', '不', '人', '都', '一', '一个', '上', '也', '很', '到', '说', '要', '去', '你', '会', '着', '没有', '看', '好', '自己', '这'}
        filtered_words = [w for w in words if len(w) > 1 and w not in stop_words]
        top_words = Counter(filtered_words).most_common(20)
        
        return {
            '评论总数': total_comments,
            '评论总点赞': total_likes,
            '平均评论点赞': round(total_likes / total_comments, 2) if total_comments > 0 else 0,
            '情感分布': sentiment_counts,
            '热门评论Top10': [
                {
                    '内容': c.get('content', '')[:100] + '...' if len(c.get('content', '')) > 100 else c.get('content', ''),
                    '点赞': c.get('like_count', 0),
                    '用户': c.get('user', {}).get('nickname', '')
                }
                for c in top_comments
            ],
            '高频关键词': [{'词': w, '次数': c} for w, c in top_words],
            '评论观点提取': self._extract_opinions(comment_texts)
        }
    
    def _extract_opinions(self, comment_texts: List[str]) -> List[Dict[str, str]]:
        """提取评论中的观点"""
        opinions = []
        
        # 简单规则提取
        for text in comment_texts[:50]:  # 只分析前50条
            # 提取建议类观点
            if any(w in text for w in ['建议', '推荐', '可以', '试试', '考虑']):
                opinions.append({
                    '类型': '建议',
                    '内容': text[:80] + '...' if len(text) > 80 else text
                })
            # 提取经验分享
            elif any(w in text for w in ['我也是', '我家', '我孩子', '我们']):
                opinions.append({
                    '类型': '经验分享',
                    '内容': text[:80] + '...' if len(text) > 80 else text
                })
            # 提取疑问
            elif any(w in text for w in ['请问', '怎么', '什么', '吗？', '呢？']):
                opinions.append({
                    '类型': '疑问',
                    '内容': text[:80] + '...' if len(text) > 80 else text
                })
        
        # 去重并限制数量
        seen = set()
        unique_opinions = []
        for op in opinions:
            if op['内容'] not in seen and len(unique_opinions) < 10:
                seen.add(op['内容'])
                unique_opinions.append(op)
        
        return unique_opinions


def run_deep_analysis(
    keyword: str,
    top_n: int = 10,
    load_comments: bool = True,
    comment_limit: int = 50
):
    """
    运行深度分析
    
    Args:
        keyword: 分析关键词
        top_n: 分析前N篇高互动笔记
        load_comments: 是否加载评论
        comment_limit: 评论数量限制
    """
    print(f"\n{'='*70}")
    print(f"🔍 开始深度分析: {keyword}")
    print(f"{'='*70}\n")
    
    # 1. 初始化组件
    search_collector = SearchCollector()
    note_collector = NoteCollector()
    deep_analyzer = DeepAnalyzer()
    json_storage = JSONStorage()
    
    # 2. 检查登录状态
    if not search_collector.check_login():
        print("❌ 请先登录小红书账号")
        return
    
    # 3. 搜索笔记
    print(f"\n📥 步骤 1: 搜索关键词 '{keyword}'...")
    notes = search_collector.search_notes(keyword, limit=50)
    
    if not notes:
        print("❌ 未获取到数据")
        return
    
    # 4. 按互动量排序，取前N篇
    print(f"\n📊 步骤 2: 筛选 Top {top_n} 高互动笔记...")
    sorted_notes = sorted(
        notes,
        key=lambda x: (
            x.get('likes', 0) + 
            x.get('collected_count', 0) + 
            x.get('comment_count', 0)
        ),
        reverse=True
    )[:top_n]
    
    print(f"✅ 已筛选 {len(sorted_notes)} 篇高互动笔记")
    
    # 5. 批量获取详情
    print(f"\n📄 步骤 3: 获取笔记详情{'和评论' if load_comments else ''}...")
    
    detailed_analysis = []
    
    for i, note in enumerate(sorted_notes, 1):
        note_id = note.get('id')
        xsec_token = note.get('xsec_token')
        title = note.get('title', '')[:30]
        
        if not note_id or not xsec_token:
            continue
        
        print(f"  [{i}/{len(sorted_notes)}] 分析: {title}...")
        
        # 获取详情（包含评论）
        detail = note_collector.get_note_detail(note_id, xsec_token)
        
        if not detail:
            continue
        
        # 如果需要更多评论，重新获取
        if load_comments and detail.get('interact_info', {}).get('comment_count', 0) > 10:
            print(f"       加载更多评论...")
            detail = note_collector._call_mcp_tool("get_feed_detail", {
                "feed_id": note_id,
                "xsec_token": xsec_token,
                "load_all_comments": True,
                "limit": comment_limit
            })
            if detail and detail.get('content'):
                try:
                    detail = json.loads(detail['content'][0]['text'])
                except:
                    pass
        
        # 分析内容
        content_analysis = deep_analyzer.analyze_content(detail)
        
        # 分析评论
        comments = detail.get('comments', [])
        comment_analysis = deep_analyzer.analyze_comments(comments) if comments else {}
        
        detailed_analysis.append({
            '笔记ID': note_id,
            '标题': note.get('title', ''),
            '作者': note.get('user', {}).get('nickname', ''),
            '互动数据': {
                '点赞': note.get('likes', 0),
                '收藏': note.get('collected_count', 0),
                '评论': note.get('comment_count', 0)
            },
            '内容分析': content_analysis,
            '评论分析': comment_analysis,
            '原文链接': f"https://www.xiaohongshu.com/explore/{note_id}"
        })
    
    print(f"✅ 成功分析 {len(detailed_analysis)} 篇笔记")
    
    # 6. 生成综合分析
    print(f"\n📊 步骤 4: 生成深度分析报告...")
    
    # 汇总分析
    summary = {
        '分析关键词': keyword,
        '分析笔记数': len(detailed_analysis),
        '总评论数': sum(a.get('评论分析', {}).get('评论总数', 0) for a in detailed_analysis),
        '整体情感分布': {
            'positive': sum(a.get('评论分析', {}).get('情感分布', {}).get('positive', 0) for a in detailed_analysis),
            'neutral': sum(a.get('评论分析', {}).get('情感分布', {}).get('neutral', 0) for a in detailed_analysis),
            'negative': sum(a.get('评论分析', {}).get('情感分布', {}).get('negative', 0) for a in detailed_analysis)
        }
    }
    
    # 提取共同话题
    all_tags = []
    for analysis in detailed_analysis:
        tags = analysis.get('内容分析', {}).get('标签分析', {}).get('标签列表', [])
        all_tags.extend(tags)
    top_tags = Counter(all_tags).most_common(10)
    summary['热门标签'] = [{'标签': t, '次数': c} for t, c in top_tags]
    
    # 提取热门观点
    all_opinions = []
    for analysis in detailed_analysis:
        opinions = analysis.get('评论分析', {}).get('评论观点提取', [])
        all_opinions.extend(opinions)
    summary['热门观点'] = all_opinions[:15]
    
    # 7. 保存结果
    report_data = {
        '汇总分析': summary,
        '详细分析': detailed_analysis
    }
    
    json_storage.save_analysis_report(report_data, 'deep', keyword)
    
    # 8. 生成 Markdown 报告
    report_path = generate_deep_report(report_data, keyword)
    
    # 9. 输出摘要
    print(f"\n{'='*70}")
    print("✅ 深度分析完成!")
    print(f"{'='*70}")
    print(f"\n📊 汇总统计:")
    print(f"  - 分析笔记数: {summary['分析笔记数']}")
    print(f"  - 总评论数: {summary['总评论数']}")
    print(f"  - 正面评价: {summary['整体情感分布']['positive']}")
    print(f"  - 中性评价: {summary['整体情感分布']['neutral']}")
    print(f"  - 负面评价: {summary['整体情感分布']['negative']}")
    
    print(f"\n🏷️ 热门标签:")
    for tag in summary['热门标签'][:5]:
        print(f"  - {tag['标签']}: {tag['次数']} 次")
    
    print(f"\n💡 热门观点:")
    for i, op in enumerate(summary['热门观点'][:5], 1):
        print(f"  {i}. [{op['类型']}] {op['内容'][:50]}...")
    
    print(f"\n📁 报告文件:")
    print(f"  - Markdown: {report_path}")
    print()
    
    return report_path


def generate_deep_report(data: Dict[str, Any], keyword: str) -> str:
    """生成深度分析报告"""
    from datetime import datetime
    import os
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"deep_analysis_{keyword}_{timestamp}.md"
    
    report_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'data', 'reports')
    os.makedirs(report_dir, exist_ok=True)
    
    filepath = os.path.join(report_dir, filename)
    
    summary = data.get('汇总分析', {})
    detailed = data.get('详细分析', [])
    
    md = []
    md.append(f"# 🔍 深度分析报告：{keyword}")
    md.append(f"\n**分析时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    md.append(f"**分析笔记数**: {summary.get('分析笔记数', 0)} 篇")
    md.append(f"**总评论数**: {summary.get('总评论数', 0)} 条\n")
    
    # 汇总分析
    md.append("## 📊 汇总分析\n")
    
    md.append("### 整体情感分布\n")
    sentiment = summary.get('整体情感分布', {})
    total = sum(sentiment.values())
    if total > 0:
        md.append(f"- **正面**: {sentiment.get('positive', 0)} ({sentiment.get('positive', 0)/total*100:.1f}%)")
        md.append(f"- **中性**: {sentiment.get('neutral', 0)} ({sentiment.get('neutral', 0)/total*100:.1f}%)")
        md.append(f"- **负面**: {sentiment.get('negative', 0)} ({sentiment.get('negative', 0)/total*100:.1f}%)")
    md.append("")
    
    md.append("### 热门标签\n")
    for tag in summary.get('热门标签', [])[:10]:
        md.append(f"- {tag['标签']}: {tag['次数']} 次")
    md.append("")
    
    md.append("### 热门观点\n")
    for i, op in enumerate(summary.get('热门观点', [])[:10], 1):
        md.append(f"{i}. **{op['类型']}**: {op['内容']}")
    md.append("")
    
    # 详细分析
    md.append("## 📝 详细分析\n")
    
    for i, analysis in enumerate(detailed, 1):
        md.append(f"### 笔记 {i}: {analysis.get('标题', '')[:40]}...")
        md.append(f"**作者**: {analysis.get('作者', '')}")
        
        interact = analysis.get('互动数据', {})
        md.append(f"**互动数据**: 👍 {interact.get('点赞', 0)} | ⭐ {interact.get('收藏', 0)} | 💬 {interact.get('评论', 0)}")
        md.append(f"**链接**: {analysis.get('原文链接', '')}")
        
        # 内容分析
        content = analysis.get('内容分析', {})
        md.append("\n**内容分析**:")
        title_analysis = content.get('标题分析', {})
        md.append(f"- 标题字数: {title_analysis.get('字数', 0)}")
        md.append(f"- 标题套路: {', '.join(title_analysis.get('套路类型', []))}")
        
        content_analysis = content.get('内容分析', {})
        md.append(f"- 内容类型: {content_analysis.get('内容类型', '')}")
        md.append(f"- 内容结构: {', '.join(content_analysis.get('结构特点', []))}")
        
        # 评论分析
        comment = analysis.get('评论分析', {})
        if comment and 'error' not in comment:
            md.append("\n**评论分析**:")
            md.append(f"- 评论数: {comment.get('评论总数', 0)}")
            md.append(f"- 平均点赞: {comment.get('平均评论点赞', 0)}")
            
            if comment.get('高频关键词'):
                md.append(f"- 高频词: {', '.join([w['词'] for w in comment.get('高频关键词', [])[:5]])}")
            
            if comment.get('热门评论Top10'):
                md.append("\n**热门评论**:")
                for c in comment.get('热门评论Top10', [])[:3]:
                    md.append(f"  - {c.get('内容', '')[:60]}... (👍 {c.get('点赞', 0)})")
        
        md.append("\n---\n")
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write('\n'.join(md))
    
    print(f"📝 深度分析报告已生成: {filepath}")
    return filepath


def main():
    parser = argparse.ArgumentParser(description='小红书深度分析工具 - 挖掘高互动笔记的内容和评论')
    parser.add_argument('--keyword', '-k', required=True, help='分析关键词')
    parser.add_argument('--top', '-t', type=int, default=10, help='分析前N篇高互动笔记 (默认: 10)')
    parser.add_argument('--comments', '-c', action='store_true', help='加载完整评论')
    parser.add_argument('--comment-limit', '-l', type=int, default=50, help='评论数量限制 (默认: 50)')
    
    args = parser.parse_args()
    
    run_deep_analysis(
        args.keyword,
        top_n=args.top,
        load_comments=args.comments,
        comment_limit=args.comment_limit
    )


if __name__ == '__main__':
    main()
