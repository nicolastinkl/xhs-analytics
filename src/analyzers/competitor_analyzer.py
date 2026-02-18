"""
竞品分析器 - 分析对标账号策略
"""
import json
from typing import Dict, List, Any
from collections import Counter
from datetime import datetime


class CompetitorAnalyzer:
    """小红书竞品分析器"""
    
    def __init__(self):
        """初始化分析器"""
        pass
    
    def analyze_competitor(
        self, 
        profile: Dict[str, Any],
        detailed_notes: List[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        分析竞品账号
        
        Args:
            profile: 用户主页数据
            detailed_notes: 详细的笔记数据（可选）
            
        Returns:
            竞品分析报告
        """
        print(f"🔍 正在分析竞品账号: {profile.get('nickname', '')}")
        
        # 基础信息
        basic_info = {
            '昵称': profile.get('nickname', ''),
            '用户ID': profile.get('user_id', ''),
            '简介': profile.get('desc', ''),
            '认证状态': '已认证' if profile.get('is_verified') else '未认证',
            '认证类型': profile.get('verified_type', '')
        }
        
        # 数据统计
        stats = {
            '关注数': profile.get('following_count', 0),
            '粉丝数': profile.get('followers_count', 0),
            '获赞与收藏': profile.get('total_liked_count', 0),
            '笔记数': profile.get('notes_count', 0)
        }
        
        # 计算粉丝互动率
        if stats['粉丝数'] > 0:
            engagement_rate = stats['获赞与收藏'] / stats['粉丝数']
            stats['粉丝互动率'] = f"{engagement_rate:.2%}"
        else:
            stats['粉丝互动率'] = "N/A"
        
        # 笔记分析
        notes = profile.get('notes', [])
        notes_analysis = self._analyze_notes(notes)
        
        # 内容策略分析
        content_strategy = self._analyze_content_strategy(notes, detailed_notes)
        
        # 优势和可借鉴点
        takeaways = self._generate_takeaways(basic_info, stats, notes_analysis)
        
        analysis = {
            '分析时间': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            '基础信息': basic_info,
            '数据统计': stats,
            '笔记分析': notes_analysis,
            '内容策略': content_strategy,
            '可借鉴点': takeaways
        }
        
        return analysis
    
    def _analyze_notes(self, notes: List[Dict[str, Any]]) -> Dict[str, Any]:
        """分析笔记数据"""
        if not notes:
            return {'error': '无笔记数据'}
        
        total = len(notes)
        
        # 互动数据
        total_likes = sum(n.get('likes', 0) for n in notes)
        total_collects = sum(n.get('collected_count', 0) for n in notes)
        total_comments = sum(n.get('comments_count', 0) for n in notes)
        
        # 爆款笔记（点赞>1000）
        viral_notes = [n for n in notes if n.get('likes', 0) >= 1000]
        
        # 优质笔记（点赞>100）
        quality_notes = [n for n in notes if n.get('likes', 0) >= 100]
        
        # 内容类型
        type_counter = Counter(n.get('type', 'normal') for n in notes)
        
        # 最佳表现笔记
        top_notes = sorted(notes, key=lambda x: x.get('likes', 0), reverse=True)[:5]
        
        return {
            '笔记总数': total,
            '总点赞': total_likes,
            '总收藏': total_collects,
            '总评论': total_comments,
            '平均点赞': round(total_likes / total, 2),
            '平均收藏': round(total_collects / total, 2),
            '爆款笔记数': len(viral_notes),
            '爆款率': f"{len(viral_notes)/total*100:.1f}%",
            '优质笔记数': len(quality_notes),
            '优质率': f"{len(quality_notes)/total*100:.1f}%",
            '内容类型分布': dict(type_counter),
            '最佳表现笔记Top5': [
                {
                    '标题': n.get('title', '')[:40] + '...' if len(n.get('title', '')) > 40 else n.get('title', ''),
                    '点赞': n.get('likes', 0),
                    '类型': n.get('type', 'normal')
                }
                for n in top_notes
            ]
        }
    
    def _analyze_content_strategy(
        self, 
        notes: List[Dict[str, Any]],
        detailed_notes: List[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """分析内容策略"""
        if not notes:
            return {}
        
        strategy = {}
        
        # 更新频率分析
        times = [n.get('time', '') for n in notes if n.get('time')]
        if times:
            strategy['内容更新'] = f"最近 {len(times)} 篇笔记"
        
        # 标题特征分析
        titles = [n.get('title', '') for n in notes if n.get('title')]
        if titles:
            # 标题长度分布
            title_lengths = [len(t) for t in titles]
            strategy['标题特征'] = {
                '平均字数': round(sum(title_lengths) / len(title_lengths), 1),
                '常见开头': self._extract_common_patterns(titles, n=3)
            }
        
        # 爆款内容特征
        viral_notes = [n for n in notes if n.get('likes', 0) >= 1000]
        if viral_notes:
            strategy['爆款特征'] = {
                '爆款标题模式': self._extract_common_patterns(
                    [n.get('title', '') for n in viral_notes], n=3
                ),
                '爆款平均点赞': round(sum(n.get('likes', 0) for n in viral_notes) / len(viral_notes), 0)
            }
        
        # 如果有详细笔记数据，分析标签策略
        if detailed_notes:
            all_tags = []
            for note in detailed_notes:
                tags = note.get('tag_list', [])
                all_tags.extend([t.get('name', '') for t in tags])
            
            if all_tags:
                tag_counter = Counter(all_tags)
                strategy['标签策略'] = {
                    '平均标签数': round(len(all_tags) / len(detailed_notes), 1),
                    '高频标签': [t[0] for t in tag_counter.most_common(5)]
                }
        
        return strategy
    
    def _extract_common_patterns(self, texts: List[str], n: int = 3) -> List[str]:
        """提取文本中的共同模式"""
        if not texts:
            return []
        
        # 简单的模式提取：找共同的前缀或关键词
        patterns = []
        
        # 检查常见前缀
        prefixes = ['如何', '为什么', '什么是', '测评', '分享', '推荐', '教程']
        for prefix in prefixes:
            count = sum(1 for t in texts if t.startswith(prefix))
            if count > 0:
                patterns.append(f"{prefix}({count}次)")
        
        return patterns[:n]
    
    def _generate_takeaways(
        self, 
        basic_info: Dict[str, Any],
        stats: Dict[str, Any],
        notes_analysis: Dict[str, Any]
    ) -> List[Dict[str, str]]:
        """生成可借鉴点"""
        takeaways = []
        
        # 基于粉丝数判断账号阶段
        followers = stats.get('粉丝数', 0)
        if followers > 100000:
            takeaways.append({
                '方面': '账号定位',
                '观察': '头部账号，具有较强的品牌影响力',
                '可借鉴': '学习其商业化路径和粉丝运营策略'
            })
        elif followers > 10000:
            takeaways.append({
                '方面': '账号定位',
                '观察': '腰部账号，处于快速成长期',
                '可借鉴': '研究其内容策略和涨粉方法'
            })
        else:
            takeaways.append({
                '方面': '账号定位',
                '观察': '新兴账号，内容有特色',
                '可借鉴': '参考其差异化定位思路'
            })
        
        # 基于爆款率
        viral_rate_str = notes_analysis.get('爆款率', '0%')
        viral_rate = float(viral_rate_str.replace('%', ''))
        if viral_rate > 20:
            takeaways.append({
                '方面': '内容策略',
                '观察': f'爆款率{viral_rate_str}，内容质量高',
                '可借鉴': '深入研究其爆款内容的标题、结构和标签策略'
            })
        
        # 基于互动数据
        avg_likes = notes_analysis.get('平均点赞', 0)
        if avg_likes > 500:
            takeaways.append({
                '方面': '互动运营',
                '观察': f'平均点赞{avg_likes}，粉丝粘性强',
                '可借鉴': '分析其评论区互动方式和粉丝维护策略'
            })
        
        # 基于内容类型
        type_dist = notes_analysis.get('内容类型分布', {})
        if type_dist.get('video', 0) > type_dist.get('normal', 0):
            takeaways.append({
                '方面': '内容形式',
                '观察': '以视频内容为主',
                '可借鉴': '学习其视频拍摄和剪辑技巧'
            })
        
        return takeaways
    
    def compare_competitors(
        self, 
        competitors_data: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        对比多个竞品账号
        
        Args:
            competitors_data: 多个竞品分析结果
            
        Returns:
            对比报告
        """
        comparison = {
            '分析时间': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            '对比账号数': len(competitors_data),
            '对比维度': {}
        }
        
        # 粉丝规模对比
        followers_rank = sorted(
            competitors_data,
            key=lambda x: x.get('数据统计', {}).get('粉丝数', 0),
            reverse=True
        )
        comparison['对比维度']['粉丝规模排名'] = [
            {
                '昵称': c.get('基础信息', {}).get('昵称'),
                '粉丝数': c.get('数据统计', {}).get('粉丝数')
            }
            for c in followers_rank
        ]
        
        # 内容质量对比（平均点赞）
        quality_rank = sorted(
            competitors_data,
            key=lambda x: x.get('笔记分析', {}).get('平均点赞', 0),
            reverse=True
        )
        comparison['对比维度']['内容质量排名'] = [
            {
                '昵称': c.get('基础信息', {}).get('昵称'),
                '平均点赞': c.get('笔记分析', {}).get('平均点赞'),
                '爆款率': c.get('笔记分析', {}).get('爆款率')
            }
            for c in quality_rank
        ]
        
        # 综合竞争力评估
        comparison['综合评估'] = self._evaluate_competitiveness(competitors_data)
        
        return comparison
    
    def _evaluate_competitiveness(
        self, 
        competitors_data: List[Dict[str, Any]]
    ) -> List[Dict[str, str]]:
        """评估竞争力"""
        evaluations = []
        
        for data in competitors_data:
            nickname = data.get('基础信息', {}).get('昵称', '')
            stats = data.get('数据统计', {})
            notes = data.get('笔记分析', {})
            
            # 计算综合得分
            score = 0
            factors = []
            
            # 粉丝规模得分
            followers = stats.get('粉丝数', 0)
            if followers > 100000:
                score += 30
                factors.append('头部账号')
            elif followers > 10000:
                score += 20
                factors.append('腰部账号')
            else:
                score += 10
                factors.append('新兴账号')
            
            # 内容质量得分
            avg_likes = notes.get('平均点赞', 0)
            if avg_likes > 1000:
                score += 30
                factors.append('内容优质')
            elif avg_likes > 500:
                score += 20
                factors.append('内容良好')
            else:
                score += 10
            
            # 爆款能力得分
            viral_rate = float(notes.get('爆款率', '0%').replace('%', ''))
            if viral_rate > 20:
                score += 20
                factors.append('爆款能力强')
            elif viral_rate > 10:
                score += 10
            
            # 活跃度得分
            notes_count = stats.get('笔记数', 0)
            if notes_count > 100:
                score += 20
                factors.append('活跃度高')
            elif notes_count > 50:
                score += 10
            
            evaluations.append({
                '账号': nickname,
                '综合得分': score,
                '竞争力': '强' if score >= 70 else '中' if score >= 50 else '弱',
                '核心优势': '、'.join(factors[:2])
            })
        
        # 按得分排序
        evaluations.sort(key=lambda x: x['综合得分'], reverse=True)
        
        return evaluations
