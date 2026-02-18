"""
测试数据分析模块
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest
from src.analyzers.content_analyzer import ContentAnalyzer
from src.analyzers.trending_analyzer import TrendingAnalyzer
from src.analyzers.competitor_analyzer import CompetitorAnalyzer
from src.analyzers.爆款_analyzer import 爆款Analyzer


class TestContentAnalyzer(unittest.TestCase):
    """测试内容分析器"""
    
    def setUp(self):
        """测试前准备"""
        self.analyzer = ContentAnalyzer()
    
    def test_analyze_title(self):
        """测试标题分析"""
        title = "绝了！这5个极简生活技巧让我省下1000元"
        result = self.analyzer.analyze_title(title)
        
        self.assertEqual(result['字数'], len(title))
        self.assertTrue(result['包含数字'])
        self.assertTrue(result['包含情绪词'])
        self.assertIn('数字型', result['套路类型'])
    
    def test_analyze_content(self):
        """测试内容分析"""
        content = """今天分享几个极简生活的小技巧：

1. 断舍离：定期清理不需要的物品
2. 记账：记录每一笔开支
3. 自制：自己动手做咖啡和午餐

希望对你有帮助！#极简生活 #省钱攻略"""
        
        result = self.analyzer.analyze_content(content)
        
        self.assertTrue(result['包含分点'])
        self.assertTrue(result['包含话题'])
        self.assertGreater(result['段落数'], 0)
    
    def test_analyze_tags(self):
        """测试标签分析"""
        tags = ['#极简生活', '#省钱攻略', '#生活方式', '#自律', '#成长']
        result = self.analyzer.analyze_tags(tags)
        
        self.assertEqual(result['标签数量'], 5)
        self.assertTrue(result['是否合规'])
    
    def test_analyze_interaction(self):
        """测试互动分析"""
        note = {
            'likes': 2000,
            'collects': 1500,
            'comments': 300
        }
        
        result = self.analyzer.analyze_interaction(note)
        
        self.assertEqual(result['总互动'], 3800)
        self.assertTrue(result['是否爆款'])
        self.assertEqual(result['内容价值'], '高收藏型')


class TestTrendingAnalyzer(unittest.TestCase):
    """测试趋势分析器"""
    
    def setUp(self):
        """测试前准备"""
        self.analyzer = TrendingAnalyzer()
    
    def test_analyze_keyword_trends(self):
        """测试关键词趋势分析"""
        test_notes = [
            {'id': '1', 'title': '笔记1', 'likes': 5000, 'collected_count': 2000, 'type': 'normal'},
            {'id': '2', 'title': '笔记2', 'likes': 3000, 'collected_count': 1000, 'type': 'video'},
            {'id': '3', 'title': '笔记3', 'likes': 100, 'collected_count': 50, 'type': 'normal'}
        ]
        
        result = self.analyzer.analyze_keyword_trends(test_notes, '测试关键词')
        
        self.assertEqual(result['关键词'], '测试关键词')
        self.assertEqual(result['基础统计']['样本数量'], 3)
        self.assertEqual(result['爆款笔记数量'], 2)
    
    def test_generate_content_ideas(self):
        """测试生成内容创意"""
        analysis = {
            '关键词': '极简生活',
            '高互动笔记Top10': [
                {'标题': '5个极简生活技巧'},
                {'标题': '如何开始极简生活'}
            ],
            '热门标签Top15': [
                {'标签': '#极简生活'},
                {'标签': '#断舍离'}
            ]
        }
        
        ideas = self.analyzer.generate_content_ideas(analysis)
        
        self.assertGreater(len(ideas), 0)


class TestCompetitorAnalyzer(unittest.TestCase):
    """测试竞品分析器"""
    
    def setUp(self):
        """测试前准备"""
        self.analyzer = CompetitorAnalyzer()
    
    def test_analyze_competitor(self):
        """测试竞品分析"""
        test_profile = {
            'nickname': '测试博主',
            'user_id': 'user123',
            'desc': '分享生活方式',
            'is_verified': True,
            'followers_count': 50000,
            'following_count': 100,
            'total_liked_count': 200000,
            'notes_count': 100,
            'notes': [
                {'id': '1', 'title': '爆款笔记1', 'likes': 5000, 'collected_count': 2000, 'type': 'normal'},
                {'id': '2', 'title': '爆款笔记2', 'likes': 3000, 'collected_count': 1500, 'type': 'video'},
                {'id': '3', 'title': '普通笔记', 'likes': 100, 'collected_count': 50, 'type': 'normal'}
            ]
        }
        
        result = self.analyzer.analyze_competitor(test_profile)
        
        self.assertEqual(result['基础信息']['昵称'], '测试博主')
        self.assertEqual(result['数据统计']['粉丝数'], 50000)
        self.assertEqual(result['笔记分析']['爆款笔记数'], 2)


class Test爆款Analyzer(unittest.TestCase):
    """测试爆款分析器"""
    
    def setUp(self):
        """测试前准备"""
        self.analyzer = 爆款Analyzer()
    
    def test_identify_viral_notes(self):
        """测试识别爆款"""
        test_notes = [
            {'id': '1', 'title': '爆款1', 'likes': 5000, 'collected_count': 2000},
            {'id': '2', 'title': '爆款2', 'likes': 3000, 'collected_count': 1000},
            {'id': '3', 'title': '普通', 'likes': 100, 'collected_count': 50}
        ]
        
        viral = self.analyzer.identify_viral_notes(test_notes)
        
        self.assertEqual(len(viral), 2)
        self.assertEqual(viral[0]['id'], '1')  # 按互动量排序
    
    def test_deep_analyze_viral(self):
        """测试深度分析爆款"""
        test_note = {
            'id': '1',
            'title': '绝了！这5个技巧让我省下1000元',
            'likes': 5000,
            'collected_count': 2000,
            'comments': 500,
            'user': {'nickname': '测试用户'},
            'time': '2024-01-01',
            'viral_level': 'A级-大爆款'
        }
        
        result = self.analyzer.deep_analyze_viral(test_note)
        
        self.assertEqual(result['基础信息']['标题'], test_note['title'])
        self.assertIn('数字', result['标题拆解']['特征'])
        self.assertGreater(len(result['成功因素']), 0)


def run_tests():
    """运行测试"""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    suite.addTests(loader.loadTestsFromTestCase(TestContentAnalyzer))
    suite.addTests(loader.loadTestsFromTestCase(TestTrendingAnalyzer))
    suite.addTests(loader.loadTestsFromTestCase(TestCompetitorAnalyzer))
    suite.addTests(loader.loadTestsFromTestCase(Test爆款Analyzer))
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_tests()
    sys.exit(0 if success else 1)
