"""
笔记详情收集器
"""
import json
from typing import Dict, Any, Optional, List
from .base_collector import BaseCollector


class NoteCollector(BaseCollector):
    """小红书笔记详情收集器"""
    
    def get_note_detail(
        self, 
        note_id: str, 
        xsec_token: str
    ) -> Optional[Dict[str, Any]]:
        """
        获取笔记详情
        
        Args:
            note_id: 笔记 ID
            xsec_token: 安全 token
            
        Returns:
            笔记详情
        """
        print(f"📄 正在获取笔记详情: {note_id}")
        
        result = self._call_mcp_tool("get_feed_detail", {
            "note_id": note_id,
            "xsec_token": xsec_token
        })
        
        content = result.get('content', [])
        if not content:
            print(f"⚠️  未获取到笔记详情: {note_id}")
            return None
        
        text_content = content[0].get('text', '{}')
        
        try:
            detail = json.loads(text_content)
            print(f"✅ 成功获取笔记详情: {note_id}")
            return detail
            
        except json.JSONDecodeError as e:
            print(f"❌ 解析笔记详情失败: {e}")
            return None
    
    def batch_get_notes(
        self, 
        note_ids: list
    ) -> List[Dict[str, Any]]:
        """
        批量获取笔记详情
        
        Args:
            note_ids: 笔记 ID 列表，每项包含 note_id 和 xsec_token
            
        Returns:
            笔记详情列表
        """
        details = []
        total = len(note_ids)
        
        print(f"🔄 开始批量获取 {total} 篇笔记详情...")
        
        for i, item in enumerate(note_ids, 1):
            note_id = item.get('note_id')
            xsec_token = item.get('xsec_token')
            
            if not note_id or not xsec_token:
                continue
            
            print(f"  [{i}/{total}] 获取笔记: {note_id}")
            
            detail = self.get_note_detail(note_id, xsec_token)
            if detail:
                details.append(detail)
        
        print(f"✅ 成功获取 {len(details)}/{total} 篇笔记详情")
        
        # 保存批量数据
        if details:
            self.save_data(details, "batch_notes", "json")
        
        return details
    
    def extract_note_stats(self, note: Dict[str, Any]) -> Dict[str, Any]:
        """
        提取笔记统计数据
        
        Args:
            note: 笔记详情
            
        Returns:
            统计数据
        """
        stats = {
            'note_id': note.get('id') or note.get('note_id'),
            'title': note.get('title', ''),
            'desc': note.get('desc', '')[:100] + '...' if len(note.get('desc', '')) > 100 else note.get('desc', ''),
            'type': note.get('type', 'normal'),
            
            # 互动数据
            'likes': note.get('interact_info', {}).get('liked_count', 0),
            'collects': note.get('interact_info', {}).get('collected_count', 0),
            'comments': note.get('interact_info', {}).get('comment_count', 0),
            'shares': note.get('interact_info', {}).get('share_count', 0),
            
            # 作者信息
            'author': note.get('user', {}).get('nickname', ''),
            'author_id': note.get('user', {}).get('user_id', ''),
            
            # 时间
            'time': note.get('time', ''),
            
            # 标签
            'tags': [tag.get('name', '') for tag in note.get('tag_list', [])],
            
            # 图片数量
            'image_count': len(note.get('image_list', [])),
        }
        
        # 计算总互动量
        stats['total_interact'] = stats['likes'] + stats['collects'] + stats['comments']
        
        return stats
    
    def extract_comments(self, note: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        提取评论数据
        
        Args:
            note: 笔记详情
            
        Returns:
            评论列表
        """
        comments = note.get('comments', [])
        extracted = []
        
        for comment in comments:
            extracted.append({
                'comment_id': comment.get('id'),
                'content': comment.get('content', ''),
                'likes': comment.get('like_count', 0),
                'user': comment.get('user', {}).get('nickname', ''),
                'time': comment.get('create_time', ''),
                'sub_comments': len(comment.get('sub_comments', []))
            })
        
        return extracted
