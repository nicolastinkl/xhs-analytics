"""
爆款分析器 - 深度拆解爆款内容
"""
import json
import re
from typing import Dict, List, Any, Tuple
from collections import Counter
from datetime import datetime
import jieba
import jieba.analyse


class 爆款Analyzer:
    """小红书爆款内容深度分析器"""
    
    def __init__(self):
        """初始化分析器"""
        # 爆款阈值
        self.viral_threshold = {
            '点赞': 1000,
            '收藏': 500,
            '评论': 100,
            '总互动': 2000
        }
    
    def identify_viral_notes(
        self, 
        notes: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        识别爆款笔记
        
        Args:
            notes: 笔记列表
            
        Returns:
            爆款笔记列表
        """
        viral_notes = []
        
        for note in notes:
            likes = note.get('likes', 0)
            collects = note.get('collected_count', 0) or note.get('collects', 0)
            comments = note.get('comment_count', 0) or note.get('comments', 0)
            total = likes + collects + comments
            
            # 判断是否为爆款
            is_viral = (
                likes >= self.viral_threshold['点赞'] or
                collects >= self.viral_threshold['收藏'] or
                total >= self.viral_threshold['总互动']
            )
            
            if is_viral:
                note['viral_score'] = total
                note['viral_level'] = self._classify_viral_level(likes, collects, comments)
                viral_notes.append(note)
        
        # 按爆款程度排序
        viral_notes.sort(key=lambda x: x['viral_score'], reverse=True)
        
        return viral_notes
    
    def _classify_viral_level(
        self, 
        likes: int, 
        collects: int, 
        comments: int
    ) -> str:
        """分类爆款等级"""
        total = likes + collects + comments
        
        if total >= 10000 or likes >= 5000:
            return 'S级-超级爆款'
        elif total >= 5000 or likes >= 2000:
            return 'A级-大爆款'
        elif total >= 2000 or likes >= 1000:
            return 'B级-中爆款'
        else:
            return 'C级-小爆款'
    
    def deep_analyze_viral(
        self, 
        note: Dict[str, Any],
        detailed_data: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        深度分析单篇爆款
        
        Args:
            note: 笔记基础数据
            detailed_data: 详细数据（可选）
            
        Returns:
            深度分析报告
        """
        analysis = {
            '基础信息': {
                '笔记ID': note.get('id') or note.get('note_id'),
                '标题': note.get('title', ''),
                '作者': note.get('user', {}).get('nickname', '') if isinstance(note.get('user'), dict) else note.get('author', ''),
                '发布时间': note.get('time', ''),
                '爆款等级': note.get('viral_level', '未知')
            },
            
            '互动数据': {
                '点赞': note.get('likes', 0),
                '收藏': note.get('collected_count', 0) or note.get('collects', 0),
                '评论': note.get('comment_count', 0) or note.get('comments', 0),
                '分享': note.get('share_count', 0) or note.get('shares', 0),
                '总互动': note.get('viral_score', 0)
            },
            
            '标题拆解': self._analyze_viral_title(note.get('title', '')),
            
            '内容拆解': self._analyze_viral_content(
                detailed_data.get('desc', '') if detailed_data else note.get('desc', '')
            ),
            
            '标签策略': self._analyze_viral_tags(
                detailed_data.get('tag_list', []) if detailed_data else note.get('tags', [])
            ),
            
            '成功因素': [],
            
            '可复用套路': []
        }
        
        # 分析成功因素
        analysis['成功因素'] = self._identify_success_factors(analysis)
        
        # 提取可复用套路
        analysis['可复用套路'] = self._extract_patterns(analysis)
        
        return analysis
    
    def _analyze_viral_title(self, title: str) -> Dict[str, Any]:
        """分析爆款标题"""
        analysis = {
            '原文': title,
            '字数': len(title),
            '特征': []
        }
        
        # 检测特征
        patterns = {
            '数字': r'\d+',
            '情绪词': r'绝了|救命|震惊|真的|太好|太棒|必看|宝藏',
            '疑问': r'如何|为什么|怎么办|是什么|吗|呢',
            '对比': r'VS|对比|区别|before|after',
            '场景': r'当|在|适合|针对|对于',
            '干货': r'干货|攻略|教程|指南|必看|收藏',
            '价格': r'\d+元|\d+块|免费|省钱',
            '人群': r'新手|小白|懒人|学生|宝妈|打工人'
        }
        
        for name, pattern in patterns.items():
            if re.search(pattern, title):
                analysis['特征'].append(name)
        
        # 标题结构分析
        if re.match(r'^\d+', title):
            analysis['结构'] = '数字开头型'
        elif re.match(r'^(如何|为什么|是什么)', title):
            analysis['结构'] = '疑问开头型'
        elif re.match(r'^(绝了|救命|震惊)', title):
            analysis['结构'] = '情绪开头型'
        else:
            analysis['结构'] = '陈述型'
        
        # 关键词提取
        analysis['关键词'] = jieba.analyse.extract_tags(title, topK=3)
        
        return analysis
    
    def _analyze_viral_content(self, content: str) -> Dict[str, Any]:
        """分析爆款内容"""
        if not content:
            return {'error': '无内容数据'}
        
        analysis = {
            '字数': len(content),
            '段落数': content.count('\n') + 1,
            '结构特点': []
        }
        
        # 检测结构特点
        if '1.' in content or '①' in content or '（1）' in content:
            analysis['结构特点'].append('分点论述')
        
        if re.search(r'[\U0001F600-\U0001F64F\U0001F300-\U0001F5FF\U0001F680-\U0001F6FF\U0001F1E0-\U0001F1FF]', content):
            analysis['结构特点'].append('使用emoji')
        
        if '#' in content:
            analysis['结构特点'].append('文内带标签')
        
        if '【' in content or '】' in content:
            analysis['结构特点'].append('使用强调符号')
        
        # 内容类型判断
        if re.search(r'第[一二三四五12345]步|首先|然后|最后', content):
            analysis['内容类型'] = '步骤教程型'
        elif re.search(r'推荐|分享|好物', content):
            analysis['内容类型'] = '好物推荐型'
        elif re.search(r'测评|评测|体验|使用', content):
            analysis['内容类型'] = '测评体验型'
        elif re.search(r'故事|经历|那天|记得', content):
            analysis['内容类型'] = '故事叙述型'
        else:
            analysis['内容类型'] = '观点分享型'
        
        # 关键词提取
        analysis['关键词'] = jieba.analyse.extract_tags(content, topK=5)
        
        # 开头和结尾分析
        lines = [l.strip() for l in content.split('\n') if l.strip()]
        if lines:
            analysis['开头'] = lines[0][:50] + '...' if len(lines[0]) > 50 else lines[0]
            analysis['结尾'] = lines[-1][:50] + '...' if len(lines[-1]) > 50 else lines[-1]
        
        return analysis
    
    def _analyze_viral_tags(self, tags: List[Any]) -> Dict[str, Any]:
        """分析爆款标签策略"""
        if not tags:
            return {'error': '无标签数据'}
        
        # 统一标签格式
        tag_names = []
        for tag in tags:
            if isinstance(tag, dict):
                tag_names.append(tag.get('name', ''))
            else:
                tag_names.append(str(tag))
        
        analysis = {
            '标签数量': len(tag_names),
            '标签列表': tag_names,
            '标签策略': []
        }
        
        # 分析标签策略
        if len(tag_names) >= 8:
            analysis['标签策略'].append('标签数量充足(8-10个)')
        
        # 检查标签类型
        has_brand = any('品牌' in t or t in ['香奈儿', '迪奥', '苹果'] for t in tag_names)
        has_category = any(t in ['穿搭', '美妆', '美食', '旅行'] for t in tag_names)
        has_style = any(t in ['日系', '韩系', '复古', '简约'] for t in tag_names)
        
        if has_brand:
            analysis['标签策略'].append('包含品牌标签')
        if has_category:
            analysis['标签策略'].append('包含品类标签')
        if has_style:
            analysis['标签策略'].append('包含风格标签')
        
        return analysis
    
    def _identify_success_factors(self, analysis: Dict[str, Any]) -> List[str]:
        """识别成功因素"""
        factors = []
        
        # 基于标题分析
        title_features = analysis.get('标题拆解', {}).get('特征', [])
        if '数字' in title_features:
            factors.append('标题使用数字，增加具体性和可信度')
        if '情绪词' in title_features:
            factors.append('标题带有情绪词，引发共鸣')
        if '疑问' in title_features:
            factors.append('标题使用疑问句，激发好奇心')
        if '干货' in title_features:
            factors.append('标题承诺价值，吸引收藏')
        
        # 基于内容分析
        content_type = analysis.get('内容拆解', {}).get('内容类型', '')
        if '教程' in content_type:
            factors.append('实用教程类内容，收藏率高')
        if '推荐' in content_type:
            factors.append('好物推荐类内容，种草效果好')
        
        structure = analysis.get('内容拆解', {}).get('结构特点', [])
        if '分点论述' in structure:
            factors.append('内容结构清晰，分点论述便于阅读')
        
        # 基于互动数据
        interaction = analysis.get('互动数据', {})
        likes = interaction.get('点赞', 0)
        collects = interaction.get('收藏', 0)
        
        if collects > likes * 0.5:
            factors.append('收藏率极高，内容实用价值高')
        
        return factors
    
    def _extract_patterns(self, analysis: Dict[str, Any]) -> List[Dict[str, str]]:
        """提取可复用套路"""
        patterns = []
        
        # 标题套路
        title = analysis.get('基础信息', {}).get('标题', '')
        title_structure = analysis.get('标题拆解', {}).get('结构', '')
        
        if title_structure == '数字开头型':
            patterns.append({
                '类型': '标题套路',
                '模板': '【数字】+【效果/结果】+【人群/场景】',
                '示例': title,
                '适用': '干货、清单、推荐类内容'
            })
        elif title_structure == '疑问开头型':
            patterns.append({
                '类型': '标题套路',
                '模板': '【如何/为什么】+【痛点/需求】+【解决方案】',
                '示例': title,
                '适用': '教程、攻略类内容'
            })
        elif title_structure == '情绪开头型':
            patterns.append({
                '类型': '标题套路',
                '模板': '【情绪词】+【发现/体验】+【推荐/分享】',
                '示例': title,
                '适用': '好物分享、体验类内容'
            })
        
        # 内容结构套路
        content_type = analysis.get('内容拆解', {}).get('内容类型', '')
        if '教程' in content_type:
            patterns.append({
                '类型': '内容结构',
                '模板': '痛点引入→步骤讲解→注意事项→总结',
                '示例': analysis.get('内容拆解', {}).get('开头', '')[:30],
                '适用': '教程、攻略类内容'
            })
        
        # 标签套路
        tags = analysis.get('标签策略', {}).get('标签列表', [])
        if len(tags) >= 5:
            patterns.append({
                '类型': '标签策略',
                '模板': '大流量标签(2-3)+精准标签(3-4)+长尾标签(2-3)',
                '示例': '、'.join(tags[:5]),
                '适用': '所有类型内容'
            })
        
        return patterns
    
    def batch_analyze_viral(
        self, 
        notes: List[Dict[str, Any]],
        detailed_notes: Dict[str, Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        批量分析爆款
        
        Args:
            notes: 笔记列表
            detailed_notes: 详细笔记数据字典 {note_id: detail}
            
        Returns:
            批量分析报告
        """
        print(f"🔥 开始批量分析爆款内容...")
        
        # 识别爆款
        viral_notes = self.identify_viral_notes(notes)
        
        if not viral_notes:
            return {
                '分析时间': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                '爆款数量': 0,
                '结论': '未找到爆款内容'
            }
        
        print(f"✅ 识别到 {len(viral_notes)} 篇爆款")
        
        # 深度分析每篇爆款
        detailed_analysis = []
        for note in viral_notes[:10]:  # 分析前10篇
            note_id = note.get('id') or note.get('note_id')
            detail = detailed_notes.get(note_id) if detailed_notes else None
            
            analysis = self.deep_analyze_viral(note, detail)
            detailed_analysis.append(analysis)
        
        # 统计爆款特征
        level_distribution = Counter(n.get('viral_level', '未知') for n in viral_notes)
        
        # 汇总成功因素
        all_factors = []
        for analysis in detailed_analysis:
            all_factors.extend(analysis.get('成功因素', []))
        top_factors = Counter(all_factors).most_common(5)
        
        # 汇总套路
        all_patterns = []
        for analysis in detailed_analysis:
            all_patterns.extend(analysis.get('可复用套路', []))
        
        report = {
            '分析时间': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            '样本总数': len(notes),
            '爆款数量': len(viral_notes),
            '爆款率': f"{len(viral_notes)/len(notes)*100:.1f}%",
            
            '爆款等级分布': dict(level_distribution),
            
            '爆款列表': [
                {
                    '标题': n.get('title', '')[:40] + '...' if len(n.get('title', '')) > 40 else n.get('title', ''),
                    '等级': n.get('viral_level'),
                    '点赞': n.get('likes', 0)
                }
                for n in viral_notes[:10]
            ],
            
            '共同成功因素': [
                {'因素': f[0], '出现次数': f[1]} 
                for f in top_factors
            ],
            
            '可复用套路汇总': all_patterns[:10],
            
            '详细分析': detailed_analysis
        }
        
        return report
