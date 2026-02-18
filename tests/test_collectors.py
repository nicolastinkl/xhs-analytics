"""
测试数据收集模块
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest
from unittest.mock import Mock, patch
from src.collectors.base_collector import BaseCollector
from src.collectors.search_collector import SearchCollector
from src.collectors.note_collector import NoteCollector
from src.collectors.user_collector import UserCollector


class TestBaseCollector(unittest.TestCase):
    """测试基础收集器"""
    
    def setUp(self):
        """测试前准备"""
        self.collector = BaseCollector()
    
    def test_load_mcp_url(self):
        """测试加载 MCP URL"""
        url = self.collector.mcp_url
        self.assertIsNotNone(url)
        self.assertIn('localhost', url)
    
    def test_save_data(self):
        """测试保存数据"""
        test_data = {'test': 'data', 'number': 123}
        filepath = self.collector.save_data(test_data, 'test_data', 'json')
        
        self.assertIsNotNone(filepath)
        self.assertTrue(os.path.exists(filepath))
        
        # 清理测试文件
        if os.path.exists(filepath):
            os.remove(filepath)


class TestSearchCollector(unittest.TestCase):
    """测试搜索收集器"""
    
    def setUp(self):
        """测试前准备"""
        self.collector = SearchCollector()
    
    def test_extract_note_ids(self):
        """测试提取笔记ID"""
        test_notes = [
            {
                'id': '12345',
                'xsec_token': 'token123',
                'title': '测试笔记1',
                'likes': 100
            },
            {
                'note_id': '67890',
                'xsec_token': 'token456',
                'title': '测试笔记2',
                'likes': 200
            }
        ]
        
        ids = self.collector.extract_note_ids(test_notes)
        
        self.assertEqual(len(ids), 2)
        self.assertEqual(ids[0]['note_id'], '12345')
        self.assertEqual(ids[0]['xsec_token'], 'token123')


class TestNoteCollector(unittest.TestCase):
    """测试笔记收集器"""
    
    def setUp(self):
        """测试前准备"""
        self.collector = NoteCollector()
    
    def test_extract_note_stats(self):
        """测试提取笔记统计"""
        test_note = {
            'id': '12345',
            'title': '测试标题',
            'desc': '测试描述内容',
            'interact_info': {
                'liked_count': 1000,
                'collected_count': 500,
                'comment_count': 100,
                'share_count': 50
            },
            'user': {
                'nickname': '测试用户',
                'user_id': 'user123'
            },
            'time': '2024-01-01',
            'tag_list': [{'name': '标签1'}, {'name': '标签2'}],
            'image_list': [{'url': 'img1'}, {'url': 'img2'}]
        }
        
        stats = self.collector.extract_note_stats(test_note)
        
        self.assertEqual(stats['note_id'], '12345')
        self.assertEqual(stats['title'], '测试标题')
        self.assertEqual(stats['likes'], 1000)
        self.assertEqual(stats['collects'], 500)
        self.assertEqual(stats['total_interact'], 1600)


class TestUserCollector(unittest.TestCase):
    """测试用户收集器"""
    
    def setUp(self):
        """测试前准备"""
        self.collector = UserCollector()
    
    def test_extract_user_stats(self):
        """测试提取用户统计"""
        test_profile = {
            'user_id': 'user123',
            'nickname': '测试用户',
            'desc': '测试简介',
            'is_verified': True,
            'verified_type': '个人认证',
            'following_count': 100,
            'followers_count': 10000,
            'total_liked_count': 50000,
            'notes_count': 50,
            'notes': [
                {'id': '1', 'title': '笔记1', 'likes': 1000, 'collected_count': 500},
                {'id': '2', 'title': '笔记2', 'likes': 2000, 'collected_count': 1000}
            ]
        }
        
        stats = self.collector.extract_user_stats(test_profile)
        
        self.assertEqual(stats['nickname'], '测试用户')
        self.assertEqual(stats['followers'], 10000)
        self.assertEqual(stats['notes_count'], 50)
        self.assertEqual(len(stats['notes']), 2)


def run_tests():
    """运行测试"""
    # 创建测试套件
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # 添加测试类
    suite.addTests(loader.loadTestsFromTestCase(TestBaseCollector))
    suite.addTests(loader.loadTestsFromTestCase(TestSearchCollector))
    suite.addTests(loader.loadTestsFromTestCase(TestNoteCollector))
    suite.addTests(loader.loadTestsFromTestCase(TestUserCollector))
    
    # 运行测试
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_tests()
    sys.exit(0 if success else 1)
