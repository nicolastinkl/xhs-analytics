"""
趋势分析器 - 分析话题趋势和热门内容
"""
import json
from typing import Dict, List, Any
from collections import Counter, defaultdict
from datetime import datetime
import os


class TrendingAnalyzer:
    """小红书趋势分析器"""
    
    def __init__(self):
        """初始化分析器"""
        pass
    
    def analyze_keyword_trends(
        self, 
        notes: List[Dict[str, Any]], 
        keyword: str
    ) -> Dict[str, Any]:
        """
        分析关键词相关内容趋势
        
        Args:
            notes: 笔记列表
            keyword: 搜索关键词
            
        Returns:
            趋势分析报告
        """
        print(f"📊 正在分析 '{keyword}' 的趋势数据...")
        
        if not notes:
            return {'error': '无数据'}
        
        # 基础统计
        total_notes = len(notes)
        
        # 互动数据统计
        total_likes = sum(n.get('likes', 0) for n in notes)
        total_collects = sum(n.get('collected_count', 0) or n.get('collects', 0) for n in notes)
        total_comments = sum(n.get('comment_count', 0) or n.get('comments', 0) for n in notes)
        
        # 内容类型分布
        content_types = Counter()
        for note in notes:
            note_type = note.get('type', 'normal')
            content_types[note_type] += 1
        
        # 热门标签统计
        all_tags = []
        for note in notes:
            tags = note.get('tag_list', []) or note.get('tags', [])
            all_tags.extend([t.get('name', t) if isinstance(t, dict) else t for t in tags])
        top_tags = Counter(all_tags).most_common(15)
        
        # 高互动笔记
        top_notes = sorted(
            notes,
            key=lambda x: x.get('likes', 0) + x.get('collected_count', 0) + x.get('comment_count', 0),
            reverse=True
        )[:10]
        
        # 爆款笔记（互动>1000）
        viral_notes = [n for n in notes if n.get('likes', 0) > 1000]
        
        analysis = {
            '分析时间': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            '关键词': keyword,
            
            '基础统计': {
                '样本数量': total_notes,
                '总点赞': total_likes,
                '总收藏': total_collects,
                '总评论': total_comments,
                '平均点赞': round(total_likes / total_notes, 2) if total_notes > 0 else 0,
                '平均收藏': round(total_collects / total_notes, 2) if total_notes > 0 else 0,
            },
            
            '内容类型分布': dict(content_types),
            
            '热门标签Top15': [
                {'标签': tag, '出现次数': count} 
                for tag, count in top_tags
            ],
            
            '爆款笔记数量': len(viral_notes),
            '爆款率': f"{len(viral_notes)/total_notes*100:.1f}%" if total_notes > 0 else "0%",
            
            '高互动笔记Top10': [
                {
                    '标题': n.get('title', '')[:40] + '...' if len(n.get('title', '')) > 40 else n.get('title', ''),
                    '点赞': n.get('likes', 0),
                    '收藏': n.get('collected_count', 0) or n.get('collects', 0),
                    '评论': n.get('comment_count', 0) or n.get('comments', 0),
                    '作者': n.get('user', {}).get('nickname', '') if isinstance(n.get('user'), dict) else n.get('author', ''),
                    # 添加用户ID和xsec_token，用于后续竞品分析
                    '用户ID': (n.get('user', {}).get('user_id', '') if isinstance(n.get('user'), dict) else '') or 
                              (n.get('noteCard', {}).get('user', {}).get('user_id', '') if isinstance(n.get('noteCard'), dict) else ''),
                    'xsec_token': n.get('xsec_token') or n.get('xsecToken', '')
                }
                for n in top_notes
            ],
            
            '内容趋势洞察': self._generate_insights(notes, top_tags)
        }
        
        return analysis
    
    def _generate_insights(
        self, 
        notes: List[Dict[str, Any]], 
        top_tags: List[tuple]
    ) -> List[str]:
        """生成趋势洞察"""
        insights = []
        
        # 基于数据生成洞察
        avg_likes = sum(n.get('likes', 0) for n in notes) / len(notes) if notes else 0
        
        if avg_likes > 5000:
            insights.append("该领域整体互动表现优秀，竞争激烈但流量可观")
        elif avg_likes > 1000:
            insights.append("该领域有一定热度，内容质量与互动呈正相关")
        else:
            insights.append("该领域相对冷门，可能是蓝海机会")
        
        # 标签洞察
        if top_tags:
            top_tag_names = [t[0] for t in top_tags[:3]]
            insights.append(f"热门标签组合: {', '.join(top_tag_names)}")
        
        # 内容形式洞察
        video_count = sum(1 for n in notes if n.get('type') == 'video')
        if video_count / len(notes) > 0.6:
            insights.append("视频内容占主导，建议优先尝试视频形式")
        elif video_count / len(notes) < 0.3:
            insights.append("图文内容为主，视频内容可能有差异化机会")
        
        # 爆款特征
        viral_count = sum(1 for n in notes if n.get('likes', 0) > 1000)
        if viral_count > 0:
            viral_rate = viral_count / len(notes)
            if viral_rate > 0.2:
                insights.append(f"爆款率较高({viral_rate*100:.1f}%)，该领域容易出爆款")
            else:
                insights.append(f"爆款率一般({viral_rate*100:.1f}%)，需要更精细的内容策略")
        
        return insights
    
    def compare_keywords(
        self, 
        keyword_data: Dict[str, List[Dict[str, Any]]]
    ) -> Dict[str, Any]:
        """
        对比多个关键词的数据表现
        
        Args:
            keyword_data: {关键词: 笔记列表}
            
        Returns:
            对比分析报告
        """
        comparison = {
            '分析时间': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            '关键词对比': {}
        }
        
        for keyword, notes in keyword_data.items():
            if not notes:
                continue
                
            total_likes = sum(n.get('likes', 0) for n in notes)
            total_collects = sum(n.get('collected_count', 0) or n.get('collects', 0) for n in notes)
            
            comparison['关键词对比'][keyword] = {
                '样本数': len(notes),
                '平均点赞': round(total_likes / len(notes), 2),
                '平均收藏': round(total_collects / len(notes), 2),
                '爆款数': sum(1 for n in notes if n.get('likes', 0) > 1000),
                '竞争激烈度': '高' if len(notes) > 100 else '中' if len(notes) > 50 else '低'
            }
        
        # 推荐关键词
        sorted_keywords = sorted(
            comparison['关键词对比'].items(),
            key=lambda x: x[1]['平均点赞'],
            reverse=True
        )
        comparison['推荐优先级'] = [k[0] for k in sorted_keywords]
        
        return comparison
    
    def generate_content_ideas(
        self, 
        trending_analysis: Dict[str, Any]
    ) -> List[Dict[str, str]]:
        """
        基于趋势分析生成内容创意
        
        Args:
            trending_analysis: 趋势分析结果
            
        Returns:
            内容创意列表
        """
        ideas = []
        keyword = trending_analysis.get('关键词', '')
        top_notes = trending_analysis.get('高互动笔记Top10', [])
        top_tags = trending_analysis.get('热门标签Top15', [])
        
        # 基于爆款标题生成创意
        for note in top_notes[:3]:
            title = note.get('标题', '')
            if title:
                ideas.append({
                    '创意方向': f'参考爆款: {title[:30]}...',
                    '建议': '借鉴标题结构，替换关键词重新创作',
                    '预期效果': '中等偏上'
                })
        
        # 基于热门标签生成创意
        if top_tags:
            tag_combinations = [t['标签'] for t in top_tags[:3]]
            ideas.append({
                '创意方向': f'标签组合: {"+".join(tag_combinations)}',
                '建议': '使用热门标签组合，提高内容曝光',
                '预期效果': '高曝光'
            })
        
        # 蓝海内容建议
        ideas.append({
            '创意方向': f'{keyword}避坑指南',
            '建议': '分享常见误区和避坑经验，实用性强容易收藏',
            '预期效果': '高收藏率'
        })
        
        ideas.append({
            '创意方向': f'新手必看的{keyword}入门攻略',
            '建议': '针对新手群体，内容门槛低，受众广',
            '预期效果': '稳定增长'
        })
        
        return ideas
