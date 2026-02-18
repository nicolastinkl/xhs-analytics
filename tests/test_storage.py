"""
测试数据存储模块
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest
import tempfile
import shutil
from src.storage.csv_storage import CSVStorage
from src.storage.json_storage import JSONStorage
from src.storage.report_generator import ReportGenerator


class TestCSVStorage(unittest.TestCase):
    """测试 CSV 存储"""
    
    def setUp(self):
        """测试前准备"""
        self.temp_dir = tempfile.mkdtemp()
        self.storage = CSVStorage(self.temp_dir)
    
    def tearDown(self):
        """测试后清理"""
        shutil.rmtree(self.temp_dir)
    
    def test_save_notes(self):
        """测试保存笔记"""
        test_notes = [
            {
                'id': '1',
                'title': '测试笔记1',
                'likes': 100,
                'user': {'nickname': '用户1'}
            },
            {
                'id': '2',
                'title': '测试笔记2',
                'likes': 200,
                'user': {'nickname': '用户2'}
            }
        ]
        
        filepath = self.storage.save_notes(test_notes, 'test_notes')
        
        self.assertIsNotNone(filepath)
        self.assertTrue(os.path.exists(filepath))
        self.assertTrue(filepath.endswith('.csv'))
    
    def test_flatten_note(self):
        """测试扁平化笔记"""
        test_note = {
            'id': '123',
            'title': '测试',
            'interact_info': {'liked_count': 100},
            'user': {'nickname': '用户', 'user_id': 'u123'},
            'tag_list': [{'name': '标签1'}, {'name': '标签2'}]
        }
        
        flat = self.storage._flatten_note(test_note)
        
        self.assertEqual(flat['note_id'], '123')
        self.assertEqual(flat['likes'], 100)
        self.assertEqual(flat['author'], '用户')


class TestJSONStorage(unittest.TestCase):
    """测试 JSON 存储"""
    
    def setUp(self):
        """测试前准备"""
        self.temp_dir = tempfile.mkdtemp()
        self.storage = JSONStorage(self.temp_dir)
    
    def tearDown(self):
        """测试后清理"""
        shutil.rmtree(self.temp_dir)
    
    def test_save_and_load(self):
        """测试保存和加载"""
        test_data = {
            'name': '测试数据',
            'items': [1, 2, 3],
            'nested': {'key': 'value'}
        }
        
        filepath = self.storage.save(test_data, 'test_data')
        loaded = self.storage.load('test_data')
        
        self.assertIsNotNone(filepath)
        self.assertTrue(os.path.exists(filepath))
        self.assertEqual(loaded['name'], '测试数据')
        self.assertEqual(loaded['items'], [1, 2, 3])
    
    def test_save_analysis_report(self):
        """测试保存分析报告"""
        report = {
            'title': '测试报告',
            'data': {'key': 'value'}
        }
        
        filepath = self.storage.save_analysis_report(report, 'test', 'keyword')
        
        self.assertIsNotNone(filepath)
        self.assertTrue(os.path.exists(filepath))


class TestReportGenerator(unittest.TestCase):
    """测试报告生成器"""
    
    def setUp(self):
        """测试前准备"""
        self.temp_dir = tempfile.mkdtemp()
        self.generator = ReportGenerator(self.temp_dir)
    
    def tearDown(self):
        """测试后清理"""
        shutil.rmtree(self.temp_dir)
    
    def test_generate_trending_report(self):
        """测试生成趋势报告"""
        analysis = {
            '分析时间': '2024-01-01 12:00:00',
            '关键词': '测试关键词',
            '基础统计': {
                '样本数量': 50,
                '总点赞': 10000,
                '平均点赞': 200
            },
            '热门标签Top15': [
                {'标签': '#标签1', '出现次数': 20},
                {'标签': '#标签2', '出现次数': 15}
            ],
            '高互动笔记Top10': [
                {'标题': '笔记1', '点赞': 1000, '收藏': 500, '评论': 100, '作者': '用户1'}
            ],
            '内容趋势洞察': ['洞察1', '洞察2']
        }
        
        filepath = self.generator.generate_trending_report(analysis, '测试关键词')
        
        self.assertIsNotNone(filepath)
        self.assertTrue(os.path.exists(filepath))
        self.assertTrue(filepath.endswith('.md'))
    
    def test_generate_viral_report(self):
        """测试生成爆款报告"""
        analysis = {
            '分析时间': '2024-01-01 12:00:00',
            '样本总数': 100,
            '爆款数量': 10,
            '爆款率': '10%',
            '爆款等级分布': {'A级': 5, 'B级': 5},
            '爆款列表': [
                {'标题': '爆款1', '等级': 'A级', '点赞': 5000}
            ],
            '共同成功因素': [
                {'因素': '标题有数字', '出现次数': 8}
            ],
            '可复用套路汇总': [
                {'类型': '标题套路', '模板': '【数字】+【效果】', '示例': '示例', '适用': '教程类'}
            ]
        }
        
        filepath = self.generator.generate_viral_report(analysis, '测试关键词')
        
        self.assertIsNotNone(filepath)
        self.assertTrue(os.path.exists(filepath))


def run_tests():
    """运行测试"""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    suite.addTests(loader.loadTestsFromTestCase(TestCSVStorage))
    suite.addTests(loader.loadTestsFromTestCase(TestJSONStorage))
    suite.addTests(loader.loadTestsFromTestCase(TestReportGenerator))
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_tests()
    sys.exit(0 if success else 1)
