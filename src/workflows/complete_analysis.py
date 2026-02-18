"""
完整分析工作流 - 趋势分析 + 深度挖掘 + 智能总结
一键完成：趋势分析 → 提取Top笔记 → 深度挖掘 → 汇总报告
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
import argparse
import json
from collections import Counter
from typing import List, Dict, Any
from datetime import datetime


class CompleteAnalyzer:
    """完整分析器 - 整合趋势分析和深度挖掘"""
    
    def __init__(self):
        self.search_collector = SearchCollector()
        self.note_collector = NoteCollector()
        self.trending_analyzer = TrendingAnalyzer()
        self.content_analyzer = ContentAnalyzer()
    
    def run_complete_analysis(
        self,
        keyword: str,
        search_limit: int = 50,
        top_n: int = 10,
        comment_limit: int = 50
    ) -> Dict[str, Any]:
        """
        运行完整分析流程
        
        Args:
            keyword: 分析关键词
            search_limit: 搜索获取的笔记数量
            top_n: 深度分析的高互动笔记数量
            comment_limit: 每篇笔记加载的评论数量
            
        Returns:
            完整分析报告
        """
        print(f"\n{'='*80}")
        print(f"🎯 开始完整分析流程: {keyword}")
        print(f"{'='*80}\n")
        
        # 步骤 1: 趋势分析
        print(f"📊 步骤 1/4: 趋势分析 - 获取 {search_limit} 条笔记...")
        notes = self.search_collector.search_notes(keyword, limit=search_limit)
        
        if not notes:
            print("❌ 未获取到数据")
            return {}
        
        # 保存原始数据
        self.search_collector.save_data(notes, f"complete_search_{keyword}", "json")
        
        # 趋势分析
        trending_analysis = self.trending_analyzer.analyze_keyword_trends(notes, keyword)
        
        print(f"✅ 趋势分析完成:")
        print(f"   - 样本数量: {trending_analysis.get('基础统计', {}).get('样本数量', 0)}")
        print(f"   - 平均点赞: {trending_analysis.get('基础统计', {}).get('平均点赞', 0)}")
        print(f"   - 爆款数量: {trending_analysis.get('爆款笔记数量', 0)}")
        
        # 步骤 2: 筛选 Top N 高互动笔记
        print(f"\n🔍 步骤 2/4: 筛选 Top {top_n} 高互动笔记...")
        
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
        
        # 显示 Top 笔记列表
        print(f"\n   Top {top_n} 笔记:")
        for i, note in enumerate(sorted_notes, 1):
            title = note.get('title', '')[:30] + '...' if len(note.get('title', '')) > 30 else note.get('title', '')
            total = note.get('likes', 0) + note.get('collected_count', 0) + note.get('comment_count', 0)
            print(f"   {i}. {title} (互动: {total})")
        
        # 步骤 3: 深度挖掘
        print(f"\n🔎 步骤 3/4: 深度挖掘 - 获取详情和评论...")
        
        detailed_notes = []
        
        for i, note in enumerate(sorted_notes, 1):
            # 处理不同的字段名格式
            note_id = note.get('id') or note.get('note_id')
            xsec_token = note.get('xsec_token') or note.get('xsecToken')
            
            # 从 noteCard 中提取
            if not note_id or not xsec_token:
                note_card = note.get('noteCard', {})
                if not note_id:
                    note_id = note_card.get('noteId') or note_card.get('id')
                if not xsec_token:
                    xsec_token = note_card.get('xsecToken')
            title = note.get('title', '')[:25]
            
            if not note_id or not xsec_token:
                continue
            
            print(f"   [{i}/{len(sorted_notes)}] 分析: {title}...")
            
            # 获取详情（包含评论）- 添加重试机制
            max_retries = 2
            detail = None
            
            for attempt in range(max_retries):
                detail = self.note_collector._call_mcp_tool("get_feed_detail", {
                    "feed_id": note_id,
                    "xsec_token": xsec_token,
                    "load_all_comments": True,
                    "limit": comment_limit,
                    "click_more_replies": False
                })
                
                if detail and detail.get('content'):
                    break
                
                if attempt < max_retries - 1:
                    print(f"      ⚠️  重试 {attempt + 1}/{max_retries}...")
                    import time
                    time.sleep(2)
            
            if not detail or not detail.get('content'):
                print("      ❌ 获取失败，跳过")
                continue
            
            try:
                note_detail = json.loads(detail['content'][0]['text'])
                
                # 分析内容
                content_analysis = self._analyze_content(note_detail)
                
                # 分析评论
                comments = note_detail.get('comments', [])
                comment_analysis = self._analyze_comments(comments) if comments else {}
                
                # 提取用户ID（从原始note或note_detail中）
                user_id = ''
                if note.get('user', {}).get('user_id'):
                    user_id = note.get('user', {}).get('user_id')
                elif note.get('noteCard', {}).get('user', {}).get('user_id'):
                    user_id = note.get('noteCard', {}).get('user', {}).get('user_id')
                elif note_detail.get('user', {}).get('user_id'):
                    user_id = note_detail.get('user', {}).get('user_id')
                
                detailed_notes.append({
                    '排名': i,
                    '笔记ID': note_id,
                    '标题': note.get('title', ''),
                    '作者': note.get('user', {}).get('nickname', '') or note.get('noteCard', {}).get('user', {}).get('nickname', ''),
                    '用户ID': user_id,
                    'xsec_token': xsec_token,
                    '互动数据': {
                        '点赞': note.get('likes', 0),
                        '收藏': note.get('collected_count', 0),
                        '评论': note.get('comment_count', 0),
                        '总互动': note.get('likes', 0) + note.get('collected_count', 0) + note.get('comment_count', 0)
                    },
                    '内容分析': content_analysis,
                    '评论分析': comment_analysis,
                    '原文链接': f"https://www.xiaohongshu.com/explore/{note_id}"
                })
                
                comment_count = len(comments)
                print(f"      ✅ 成功 (评论: {comment_count})")
                
            except Exception as e:
                print(f"      ❌ 解析错误: {e}")
                continue
        
        print(f"\n✅ 深度挖掘完成: {len(detailed_notes)}/{len(sorted_notes)} 篇")
        
        # 步骤 4: 汇总分析
        print(f"\n📈 步骤 4/4: 生成汇总分析报告...")
        
        summary = self._generate_summary(trending_analysis, detailed_notes)
        
        # 保存完整报告
        complete_report = {
            '分析关键词': keyword,
            '分析时间': datetime.now().isoformat(),
            '趋势分析': trending_analysis,
            '深度挖掘': {
                '分析笔记数': len(detailed_notes),
                '详细分析': detailed_notes
            },
            '汇总洞察': summary
        }
        
        # 保存 JSON
        json_storage = JSONStorage()
        json_storage.save_analysis_report(complete_report, 'complete', keyword)
        
        # 生成 Markdown 报告
        report_path = self._generate_markdown_report(complete_report, keyword)
        
        # 输出摘要
        self._print_summary(summary, detailed_notes)
        
        return complete_report
    
    def _analyze_content(self, note_detail: Dict[str, Any]) -> Dict[str, Any]:
        """分析笔记内容"""
        return {
            '标题分析': self.content_analyzer.analyze_title(note_detail.get('title', '')),
            '内容分析': self.content_analyzer.analyze_content(note_detail.get('desc', '')),
            '标签': [t.get('name', '') for t in note_detail.get('tag_list', [])],
            '图片数': len(note_detail.get('image_list', []))
        }
    
    def _analyze_comments(self, comments: List[Dict[str, Any]]) -> Dict[str, Any]:
        """分析评论数据"""
        if not comments:
            return {'error': '无评论数据'}
        
        total = len(comments)
        total_likes = sum(c.get('like_count', 0) for c in comments)
        
        # 热门评论
        top_comments = sorted(comments, key=lambda x: x.get('like_count', 0), reverse=True)[:5]
        
        # 情感分析
        positive_words = ['好', '棒', '赞', '喜欢', '感谢', '有用', '干货', '收藏', '对', '确实']
        negative_words = ['差', '坑', '骗', '失望', '没用', '垃圾', '踩雷', '不好', '错']
        
        sentiment = {'positive': 0, 'neutral': 0, 'negative': 0}
        for c in comments:
            text = c.get('content', '')
            pos = sum(1 for w in positive_words if w in text)
            neg = sum(1 for w in negative_words if w in text)
            
            if pos > neg:
                sentiment['positive'] += 1
            elif neg > pos:
                sentiment['negative'] += 1
            else:
                sentiment['neutral'] += 1
        
        # 高频词
        all_text = ' '.join([c.get('content', '') for c in comments])
        import jieba
        words = [w for w in jieba.cut(all_text) if len(w) > 1]
        stop_words = {'的', '了', '是', '我', '有', '和', '就', '不', '人', '都', '一', '上', '也', '很', '到', '说', '要', '去', '你', '会', '着', '没有', '看', '好', '自己', '这', '那'}
        filtered = [w for w in words if w not in stop_words]
        top_words = Counter(filtered).most_common(15)
        
        # 观点提取
        opinions = []
        for c in comments[:30]:
            text = c.get('content', '')
            if any(w in text for w in ['建议', '推荐', '可以', '试试']):
                opinions.append({'类型': '建议', '内容': text[:60]})
            elif any(w in text for w in ['我也是', '我家', '我孩子']):
                opinions.append({'类型': '经验', '内容': text[:60]})
            elif any(w in text for w in ['请问', '怎么', '什么']):
                opinions.append({'类型': '疑问', '内容': text[:60]})
        
        return {
            '评论总数': total,
            '总点赞': total_likes,
            '平均点赞': round(total_likes / total, 2) if total > 0 else 0,
            '情感分布': sentiment,
            '热门评论': [{'内容': c.get('content', '')[:80], '点赞': c.get('like_count', 0)} for c in top_comments],
            '高频词': [{'词': w, '次数': c} for w, c in top_words],
            '观点提取': opinions[:10]
        }
    
    def _generate_summary(self, trending: Dict, detailed: List) -> Dict[str, Any]:
        """生成汇总洞察"""
        summary = {
            '样本概况': {
                '搜索样本数': trending.get('基础统计', {}).get('样本数量', 0),
                '深度分析数': len(detailed),
                '总评论数': sum(d.get('评论分析', {}).get('评论总数', 0) for d in detailed)
            },
            '内容趋势': {
                '热门标签': trending.get('热门标签Top15', [])[:10],
                '内容类型分布': trending.get('内容类型分布', {})
            },
            '互动表现': {
                '平均点赞': trending.get('基础统计', {}).get('平均点赞', 0),
                '爆款率': trending.get('爆款率', '0%'),
                '最佳表现': detailed[0].get('标题', '')[:40] if detailed else ''
            }
        }
        
        # 汇总评论情感
        total_sentiment = {'positive': 0, 'neutral': 0, 'negative': 0}
        for d in detailed:
            s = d.get('评论分析', {}).get('情感分布', {})
            for k in total_sentiment:
                total_sentiment[k] += s.get(k, 0)
        summary['整体情感分布'] = total_sentiment
        
        # 汇总高频词
        all_words = []
        for d in detailed:
            all_words.extend(d.get('评论分析', {}).get('高频词', []))
        
        word_counter = Counter({w['词']: w['次数'] for w in all_words})
        summary['热门话题词'] = [{'词': w, '次数': c} for w, c in word_counter.most_common(15)]
        
        # 汇总观点
        all_opinions = []
        for d in detailed:
            all_opinions.extend(d.get('评论分析', {}).get('观点提取', []))
        summary['核心观点'] = all_opinions[:15]
        
        # 内容特征总结
        title_patterns = []
        content_types = []
        for d in detailed:
            title_patterns.extend(d.get('内容分析', {}).get('标题分析', {}).get('套路类型', []))
            content_types.append(d.get('内容分析', {}).get('内容分析', {}).get('内容类型', ''))
        
        summary['标题套路分布'] = dict(Counter(title_patterns).most_common(5))
        summary['内容类型分布'] = dict(Counter(content_types).most_common(5))
        
        return summary
    
    def _generate_markdown_report(self, data: Dict, keyword: str) -> str:
        """生成 Markdown 报告"""
        report_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'data', 'reports')
        os.makedirs(report_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"complete_analysis_{keyword}_{timestamp}.md"
        filepath = os.path.join(report_dir, filename)
        
        trending = data.get('趋势分析', {})
        detailed = data.get('深度挖掘', {}).get('详细分析', [])
        summary = data.get('汇总洞察', {})
        
        md = []
        md.append(f"# 🎯 完整分析报告：{keyword}")
        md.append(f"\n**分析时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        md.append(f"**搜索样本**: {summary.get('样本概况', {}).get('搜索样本数', 0)} 篇")
        md.append(f"**深度分析**: {summary.get('样本概况', {}).get('深度分析数', 0)} 篇")
        md.append(f"**总评论数**: {summary.get('样本概况', {}).get('总评论数', 0)} 条\n")
        
        # 一、核心洞察
        md.append("## 一、核心洞察\n")
        
        md.append("### 📊 整体数据表现\n")
        md.append(f"- **平均点赞**: {summary.get('互动表现', {}).get('平均点赞', 0)}")
        md.append(f"- **爆款率**: {summary.get('互动表现', {}).get('爆款率', '0%')}")
        md.append(f"- **最佳笔记**: {summary.get('互动表现', {}).get('最佳表现', '')}\n")
        
        md.append("### 😊 用户情感分布\n")
        sentiment = summary.get('整体情感分布', {})
        total = sum(sentiment.values())
        if total > 0:
            md.append(f"- **正面**: {sentiment.get('positive', 0)} ({sentiment.get('positive', 0)/total*100:.1f}%)")
            md.append(f"- **中性**: {sentiment.get('neutral', 0)} ({sentiment.get('neutral', 0)/total*100:.1f}%)")
            md.append(f"- **负面**: {sentiment.get('negative', 0)} ({sentiment.get('negative', 0)/total*100:.1f}%)")
        md.append("")
        
        md.append("### 🏷️ 热门标签\n")
        for tag in summary.get('内容趋势', {}).get('热门标签', [])[:8]:
            md.append(f"- {tag.get('标签', '')}: {tag.get('出现次数', 0)} 次")
        md.append("")
        
        md.append("### 🔥 热门话题词\n")
        for word in summary.get('热门话题词', [])[:10]:
            md.append(f"- {word.get('词', '')}: {word.get('次数', 0)} 次")
        md.append("")
        
        md.append("### 💡 核心观点\n")
        for i, op in enumerate(summary.get('核心观点', [])[:8], 1):
            md.append(f"{i}. **{op.get('类型', '')}**: {op.get('内容', '')}")
        md.append("")
        
        # 二、内容特征分析
        md.append("## 二、内容特征分析\n")
        
        md.append("### 📝 标题套路\n")
        for pattern, count in summary.get('标题套路分布', {}).items():
            md.append(f"- {pattern}: {count} 次")
        md.append("")
        
        md.append("### 📱 内容类型\n")
        for ctype, count in summary.get('内容类型分布', {}).items():
            md.append(f"- {ctype}: {count} 篇")
        md.append("")
        
        # 三、Top 笔记列表（含用户ID和xsec_token）
        md.append("## 三、Top 笔记列表\n")
        md.append("> 💡 **提示**: 以下表格包含用户ID和xsec_token，可直接用于竞品分析\n")
        
        # 简化的Top笔记表格
        md.append("| 排名 | 标题 | 点赞 | 收藏 | 评论 | 作者 | 用户ID | xsec_token |")
        md.append("|------|------|------|------|------|------|--------|------------|")
        for note in detailed:
            title = note.get('标题', '')[:20] + '...' if len(note.get('标题', '')) > 20 else note.get('标题', '')
            interact = note.get('互动数据', {})
            # 从原文链接中提取笔记ID
            note_url = note.get('原文链接', '')
            # 这里需要从原始数据中获取用户ID和xsec_token
            md.append(f"| {note.get('排名', 0)} | {title} | {interact.get('点赞', 0)} | {interact.get('收藏', 0)} | {interact.get('评论', 0)} | {note.get('作者', '')[:8]} | 见下方详情 | 见下方详情 |")
        md.append("")
        
        # 详细的用户ID和xsec_token表格（可折叠）
        md.append("<details>")
        md.append("<summary>📋 点击查看完整用户ID和xsec_token（用于竞品分析）</summary>")
        md.append("")
        md.append("| 排名 | 笔记ID | 用户ID | xsec_token |")
        md.append("|------|--------|--------|------------|")
        for note in detailed:
            note_id_short = note.get('笔记ID', '')[:20] + '...' if len(note.get('笔记ID', '')) > 20 else note.get('笔记ID', '')
            user_id = note.get('用户ID', '')
            xsec_token = note.get('xsec_token', '')
            md.append(f"| {note.get('排名', 0)} | `{note_id_short}` | `{user_id}` | `{xsec_token}` |")
        md.append("")
        md.append("</details>")
        md.append("")
        
        # 四、Top 笔记深度分析
        md.append("## 四、Top 笔记深度分析\n")
        
        for note in detailed:
            md.append(f"### 排名 {note.get('排名', 0)}: {note.get('标题', '')[:40]}...")
            md.append(f"**作者**: {note.get('作者', '')}")
            
            interact = note.get('互动数据', {})
            md.append(f"**互动**: 👍 {interact.get('点赞', 0)} | ⭐ {interact.get('收藏', 0)} | 💬 {interact.get('评论', 0)}")
            md.append(f"**链接**: {note.get('原文链接', '')}")
            
            # 内容分析
            content = note.get('内容分析', {})
            title_analysis = content.get('标题分析', {})
            md.append(f"\n**标题特征**: {', '.join(title_analysis.get('套路类型', []))}")
            
            content_analysis = content.get('内容分析', {})
            md.append(f"**内容类型**: {content_analysis.get('内容类型', '')}")
            md.append(f"**标签**: {', '.join(content.get('标签', [])[:5])}")
            
            # 评论分析
            comment = note.get('评论分析', {})
            if comment and 'error' not in comment:
                md.append(f"\n**评论分析**:")
                md.append(f"- 评论数: {comment.get('评论总数', 0)}")
                
                sentiment = comment.get('情感分布', {})
                md.append(f"- 情感: 😊{sentiment.get('positive', 0)} 😐{sentiment.get('neutral', 0)} 😞{sentiment.get('negative', 0)}")
                
                if comment.get('高频词'):
                    words = [w['词'] for w in comment.get('高频词', [])[:5]]
                    md.append(f"- 高频词: {', '.join(words)}")
                
                if comment.get('热门评论'):
                    md.append(f"\n**热门评论**:")
                    for c in comment.get('热门评论', [])[:2]:
                        md.append(f"  - {c.get('内容', '')[:60]}... (👍 {c.get('点赞', 0)})")
            
            md.append("\n---\n")
        
        # 四、Actionable Insights
        md.append("## 四、Actionable Insights\n")
        md.append("基于以上分析，建议：\n")
        md.append("1. **内容方向**: 参考热门标签和话题词创作内容")
        md.append("2. **标题策略**: 使用高频出现的标题套路")
        md.append("3. **互动引导**: 关注用户疑问点，在内容中主动解答")
        md.append("4. **情感共鸣**: 正面情感占比高，保持积极向上的调性")
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write('\n'.join(md))
        
        print(f"📝 完整分析报告已生成: {filepath}")
        return filepath
    
    def _print_summary(self, summary: Dict, detailed: List):
        """打印摘要"""
        print(f"\n{'='*80}")
        print("✅ 完整分析完成!")
        print(f"{'='*80}")
        
        print(f"\n📊 样本概况:")
        print(f"  - 搜索样本: {summary.get('样本概况', {}).get('搜索样本数', 0)} 篇")
        print(f"  - 深度分析: {summary.get('样本概况', {}).get('深度分析数', 0)} 篇")
        print(f"  - 总评论数: {summary.get('样本概况', {}).get('总评论数', 0)} 条")
        
        print(f"\n😊 情感分布:")
        s = summary.get('整体情感分布', {})
        total = sum(s.values())
        if total > 0:
            print(f"  - 正面: {s.get('positive', 0)} ({s.get('positive', 0)/total*100:.1f}%)")
            print(f"  - 中性: {s.get('neutral', 0)} ({s.get('neutral', 0)/total*100:.1f}%)")
            print(f"  - 负面: {s.get('negative', 0)} ({s.get('negative', 0)/total*100:.1f}%)")
        
        print(f"\n🏷️ 热门标签:")
        for tag in summary.get('内容趋势', {}).get('热门标签', [])[:5]:
            print(f"  - {tag.get('标签', '')}: {tag.get('出现次数', 0)} 次")
        
        print(f"\n🔥 热门话题词:")
        for word in summary.get('热门话题词', [])[:5]:
            print(f"  - {word.get('词', '')}: {word.get('次数', 0)} 次")
        
        print(f"\n💡 核心观点:")
        for i, op in enumerate(summary.get('核心观点', [])[:5], 1):
            print(f"  {i}. [{op.get('类型', '')}] {op.get('内容', '')[:50]}...")


def main():
    parser = argparse.ArgumentParser(
        description='小红书完整分析工具 - 趋势分析 + 深度挖掘 + 智能总结'
    )
    parser.add_argument('--keyword', '-k', required=True, help='分析关键词')
    parser.add_argument('--search-limit', '-s', type=int, default=50, help='搜索笔记数量 (默认: 50)')
    parser.add_argument('--top', '-t', type=int, default=10, help='深度分析Top N篇 (默认: 10)')
    parser.add_argument('--comment-limit', '-c', type=int, default=50, help='每篇评论数量 (默认: 50)')
    
    args = parser.parse_args()
    
    analyzer = CompleteAnalyzer()
    analyzer.run_complete_analysis(
        args.keyword,
        search_limit=args.search_limit,
        top_n=args.top,
        comment_limit=args.comment_limit
    )


if __name__ == '__main__':
    main()
