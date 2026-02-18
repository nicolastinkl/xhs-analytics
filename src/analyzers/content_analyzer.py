"""
内容分析器 - 分析单篇或多篇内容特征
"""
import re
import json
import jieba
import jieba.analyse
from typing import Dict, List, Any, Tuple
from collections import Counter
import os


class ContentAnalyzer:
    """小红书内容分析器"""
    
    def __init__(self):
        """初始化分析器"""
        # 加载自定义词典（如果有）
        self._load_custom_dict()
        
        # 加载分析规则
        self.rules = self._load_rules()
    
    def _load_custom_dict(self):
        """加载自定义词典"""
        # 可以添加小红书常用词汇
        custom_words = ['小红书', '种草', '拔草', '打卡', '干货', '避雷', '测评']
        for word in custom_words:
            jieba.add_word(word)
    
    def _load_rules(self) -> Dict[str, Any]:
        """加载分析规则"""
        current_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(os.path.dirname(current_dir))
        rules_path = os.path.join(project_root, 'config', 'analysis_rules.json')
        
        try:
            with open(rules_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            # 默认规则
            return {
                '爆款阈值': {'点赞': 1000, '收藏': 500, '评论': 100},
                '标题套路模板': {
                    '数字型': ['X个', 'X款', 'X种', 'Top X'],
                    '情绪型': ['绝了', '救命', '谁懂啊', '真的', '震惊'],
                    '疑问型': ['如何', '为什么', '怎么办', '是什么']
                }
            }
    
    def analyze_title(self, title: str) -> Dict[str, Any]:
        """
        分析标题特征
        
        Args:
            title: 标题文本
            
        Returns:
            标题分析结果
        """
        analysis = {
            '原始标题': title,
            '字数': len(title),
            '是否合规': len(title) <= 20,
            
            # 特征检测
            '包含数字': bool(re.search(r'\d+', title)),
            '包含表情': bool(re.search(r'[\U0001F600-\U0001F64F\U0001F300-\U0001F5FF\U0001F680-\U0001F6FF\U0001F1E0-\U0001F1FF]', title)),
            '包含疑问词': bool(re.search(r'如何|什么|为什么|怎么|吗|呢', title)),
            '包含情绪词': bool(re.search(r'绝了|救命|震惊|真的|太好|太棒|必看', title)),
            '包含价格': bool(re.search(r'\d+元|\d+块|\d+\$|\d+￥', title)),
            
            # 套路匹配
            '套路类型': self._detect_title_pattern(title),
            
            # 关键词提取
            '关键词': jieba.analyse.extract_tags(title, topK=3)
        }
        
        return analysis
    
    def _detect_title_pattern(self, title: str) -> List[str]:
        """检测标题套路类型"""
        patterns = []
        
        # 数字型
        if re.search(r'\d+个|\d+款|\d+种|Top \d+', title):
            patterns.append('数字型')
        
        # 情绪型
        if re.search(r'绝了|救命|谁懂啊|真的|震惊|太好|太棒', title):
            patterns.append('情绪型')
        
        # 疑问型
        if re.search(r'如何|为什么|怎么办|是什么|值得吗', title):
            patterns.append('疑问型')
        
        # 对比型
        if re.search(r'VS|对比|区别|before|after|前后', title):
            patterns.append('对比型')
        
        # 场景型
        if re.search(r'当|在|适合|针对|对于', title):
            patterns.append('场景型')
        
        # 干货型
        if re.search(r'干货|攻略|教程|指南|必看|收藏', title):
            patterns.append('干货型')
        
        return patterns if patterns else ['常规型']
    
    def analyze_content(self, content: str) -> Dict[str, Any]:
        """
        分析内容正文
        
        Args:
            content: 正文内容
            
        Returns:
            内容分析结果
        """
        # 分词
        words = list(jieba.cut(content))
        
        analysis = {
            '字数': len(content),
            '是否合规': len(content) <= 1000,
            '段落数': content.count('\n') + 1,
            
            # 结构特征
            '包含分点': '1.' in content or '①' in content or '（1）' in content,
            '包含emoji': bool(re.search(r'[\U0001F600-\U0001F64F\U0001F300-\U0001F5FF\U0001F680-\U0001F6FF\U0001F1E0-\U0001F1FF]', content)),
            '包含话题': '#' in content,
            '包含@': '@' in content,
            
            # 关键词
            '高频词': Counter(words).most_common(5),
            '关键词': jieba.analyse.extract_tags(content, topK=5),
            
            # 内容类型推测
            '内容类型': self._detect_content_type(content)
        }
        
        return analysis
    
    def _detect_content_type(self, content: str) -> str:
        """检测内容类型"""
        if re.search(r'教程|步骤|方法|攻略|怎么做', content):
            return '教程/攻略'
        elif re.search(r'测评|评测|体验|使用感受', content):
            return '测评/体验'
        elif re.search(r'推荐|分享|好物|安利', content):
            return '好物推荐'
        elif re.search(r'日常|生活|记录|vlog', content):
            return '生活记录'
        elif re.search(r'穿搭|搭配|OOTD|衣服', content):
            return '穿搭分享'
        elif re.search(r'美食|食谱|餐厅|好吃', content):
            return '美食分享'
        else:
            return '其他'
    
    def analyze_tags(self, tags: List[str]) -> Dict[str, Any]:
        """
        分析标签策略
        
        Args:
            tags: 标签列表
            
        Returns:
            标签分析结果
        """
        analysis = {
            '标签数量': len(tags),
            '是否合规': len(tags) <= 10,
            '标签列表': tags,
            
            # 标签类型分类
            '标签分类': self._classify_tags(tags)
        }
        
        return analysis
    
    def _classify_tags(self, tags: List[str]) -> Dict[str, List[str]]:
        """对标签进行分类"""
        classified = {
            '大流量标签': [],
            '垂直领域标签': [],
            '长尾标签': [],
            '其他标签': []
        }
        
        big_tags = ['生活', '日常', '穿搭', '美食', '旅行', '美妆', '护肤']
        vertical_tags = ['职场', '学习', '健身', '家居', '母婴', '数码']
        long_tail_tags = ['小众', '宝藏', '干货', '测评', '攻略', '避雷']
        
        for tag in tags:
            tag_clean = tag.replace('#', '').replace('@', '')
            if any(t in tag_clean for t in big_tags):
                classified['大流量标签'].append(tag)
            elif any(t in tag_clean for t in vertical_tags):
                classified['垂直领域标签'].append(tag)
            elif any(t in tag_clean for t in long_tail_tags):
                classified['长尾标签'].append(tag)
            else:
                classified['其他标签'].append(tag)
        
        return classified
    
    def analyze_interaction(self, note: Dict[str, Any]) -> Dict[str, Any]:
        """
        分析互动数据
        
        Args:
            note: 笔记数据
            
        Returns:
            互动分析结果
        """
        likes = note.get('likes', 0)
        collects = note.get('collects', 0) or note.get('collected_count', 0)
        comments = note.get('comments', 0) or note.get('comment_count', 0)
        shares = note.get('shares', 0) or note.get('share_count', 0)
        
        total = likes + collects + comments + shares
        
        # 判断是否为爆款
        viral_threshold = self.rules.get('爆款阈值', {})
        is_viral = (
            likes >= viral_threshold.get('点赞', 1000) or
            collects >= viral_threshold.get('收藏', 500) or
            total >= viral_threshold.get('总互动', 2000)
        )
        
        analysis = {
            '点赞': likes,
            '收藏': collects,
            '评论': comments,
            '分享': shares,
            '总互动': total,
            
            # 互动率（假设曝光量为总互动的10-50倍）
            '收藏点赞比': round(collects / likes, 2) if likes > 0 else 0,
            '评论点赞比': round(comments / likes, 2) if likes > 0 else 0,
            
            # 爆款判断
            '是否爆款': is_viral,
            '内容价值': '高收藏型' if collects > likes * 0.3 else '高点赞型'
        }
        
        return analysis
    
    def analyze_note(self, note: Dict[str, Any]) -> Dict[str, Any]:
        """
        完整分析单篇笔记
        
        Args:
            note: 笔记数据
            
        Returns:
            完整分析报告
        """
        return {
            '基础信息': {
                '笔记ID': note.get('note_id') or note.get('id'),
                '作者': note.get('author') or note.get('user', {}).get('nickname'),
                '发布时间': note.get('time', '')
            },
            '标题分析': self.analyze_title(note.get('title', '')),
            '内容分析': self.analyze_content(note.get('desc', '')),
            '标签分析': self.analyze_tags(note.get('tags', [])),
            '互动分析': self.analyze_interaction(note)
        }
