"""
CSV 数据存储模块
"""
import csv
import os
from typing import List, Dict, Any
from datetime import datetime


class CSVStorage:
    """CSV 数据存储器"""
    
    def __init__(self, data_dir: str = None):
        """
        初始化存储器
        
        Args:
            data_dir: 数据存储目录，默认使用项目 data/processed
        """
        if data_dir is None:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.dirname(os.path.dirname(current_dir))
            data_dir = os.path.join(project_root, 'data', 'processed')
        
        self.data_dir = data_dir
        os.makedirs(data_dir, exist_ok=True)
    
    def save_notes(
        self, 
        notes: List[Dict[str, Any]], 
        filename: str = None
    ) -> str:
        """
        保存笔记数据到 CSV
        
        Args:
            notes: 笔记列表
            filename: 文件名（不含路径和扩展名）
            
        Returns:
            保存的文件路径
        """
        if not notes:
            print("⚠️  无数据可保存")
            return None
        
        if filename is None:
            filename = f"notes_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        filepath = os.path.join(self.data_dir, f"{filename}.csv")
        
        # 提取统一格式的字段
        flat_notes = [self._flatten_note(note) for note in notes]
        
        # 获取所有字段
        fieldnames = set()
        for note in flat_notes:
            fieldnames.update(note.keys())
        fieldnames = sorted(fieldnames)
        
        # 写入 CSV
        with open(filepath, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(flat_notes)
        
        print(f"💾 CSV 数据已保存: {filepath}")
        return filepath
    
    def _flatten_note(self, note: Dict[str, Any]) -> Dict[str, Any]:
        """将嵌套笔记数据扁平化"""
        flat = {}
        
        # 处理小红书 API 返回的数据结构 (noteCard 嵌套格式)
        note_card = note.get('noteCard', {})
        if note_card:
            # 使用 noteCard 中的数据
            flat['note_id'] = note.get('id', '')
            flat['title'] = note_card.get('displayTitle', '')
            flat['desc'] = ''  # 搜索结果中通常没有描述
            flat['type'] = note_card.get('type', 'normal')
            flat['time'] = ''
            
            # 互动数据 (在 noteCard.interactInfo 中)
            interact = note_card.get('interactInfo', {})
            # 注意: API 返回的是字符串数字，需要转换
            flat['likes'] = int(interact.get('likedCount', '0') or '0')
            flat['collects'] = int(interact.get('collectedCount', '0') or '0')
            flat['comments'] = int(interact.get('commentCount', '0') or '0')
            flat['shares'] = int(interact.get('sharedCount', '0') or '0')
            
            # 作者信息 (在 noteCard.user 中)
            user = note_card.get('user', {})
            flat['author'] = user.get('nickname', '')
            flat['author_id'] = user.get('userId', '')
            
            # xsec_token (用于获取详情)
            flat['xsec_token'] = note.get('xsecToken', '')
        else:
            # 原有扁平格式处理逻辑
            flat['note_id'] = note.get('id') or note.get('note_id', '')
            flat['title'] = note.get('title', '')
            flat['desc'] = note.get('desc', '')[:200] if note.get('desc') else ''
            flat['type'] = note.get('type', 'normal')
            flat['time'] = note.get('time', '')
            
            # 互动数据
            interact = note.get('interact_info', {})
            flat['likes'] = interact.get('liked_count', 0) or note.get('likes', 0)
            flat['collects'] = interact.get('collected_count', 0) or note.get('collects', 0) or note.get('collected_count', 0)
            flat['comments'] = interact.get('comment_count', 0) or note.get('comments', 0) or note.get('comment_count', 0)
            flat['shares'] = interact.get('share_count', 0) or note.get('shares', 0)
            
            # 作者信息
            user = note.get('user', {})
            if isinstance(user, dict):
                flat['author'] = user.get('nickname', '')
                flat['author_id'] = user.get('user_id', '')
            else:
                flat['author'] = note.get('author', '')
                flat['author_id'] = ''
        
        # 标签
        tags = note.get('tag_list', []) or note.get('tags', [])
        if tags and isinstance(tags[0], dict):
            flat['tags'] = '|'.join(t.get('name', '') for t in tags)
        else:
            flat['tags'] = '|'.join(str(t) for t in tags) if tags else ''
        
        # 图片数量
        flat['image_count'] = len(note.get('image_list', []))
        
        # 总互动
        flat['total_interact'] = flat['likes'] + flat['collects'] + flat['comments']
        
        return flat
    
    def save_analysis_result(
        self, 
        data: List[Dict[str, Any]], 
        filename: str,
        fieldnames: List[str] = None
    ) -> str:
        """
        保存分析结果到 CSV
        
        Args:
            data: 数据列表
            filename: 文件名
            fieldnames: 指定字段顺序
            
        Returns:
            保存的文件路径
        """
        if not data:
            print("⚠️  无数据可保存")
            return None
        
        filepath = os.path.join(self.data_dir, f"{filename}.csv")
        
        # 如果没有指定字段，从数据中提取
        if fieldnames is None:
            fieldnames = set()
            for item in data:
                fieldnames.update(item.keys())
            fieldnames = sorted(fieldnames)
        
        # 确保所有数据都有指定字段
        normalized_data = []
        for item in data:
            normalized_item = {k: item.get(k, '') for k in fieldnames}
            normalized_data.append(normalized_item)
        
        with open(filepath, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(normalized_data)
        
        print(f"💾 分析结果已保存: {filepath}")
        return filepath
    
    def load_notes(self, filename: str) -> List[Dict[str, Any]]:
        """
        从 CSV 加载笔记数据
        
        Args:
            filename: 文件名（不含路径）
            
        Returns:
            笔记列表
        """
        filepath = os.path.join(self.data_dir, filename)
        if not os.path.exists(filepath):
            print(f"⚠️  文件不存在: {filepath}")
            return []
        
        notes = []
        with open(filepath, 'r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            for row in reader:
                notes.append(dict(row))
        
        print(f"📂 从 CSV 加载了 {len(notes)} 条数据")
        return notes
