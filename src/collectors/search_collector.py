"""
搜索数据收集器
"""
import json
from typing import List, Dict, Any, Optional
from .base_collector import BaseCollector


class SearchCollector(BaseCollector):
    """小红书搜索数据收集器"""
    
    def search_notes(
        self, 
        keyword: str, 
        limit: int = 20,
        sort_by: str = "general"
    ) -> List[Dict[str, Any]]:
        """
        搜索笔记
        
        Args:
            keyword: 搜索关键词
            limit: 获取数量
            sort_by: 排序方式 (general-综合, hot-最热, latest-最新)
            
        Returns:
            笔记列表
        """
        print(f"🔍 正在搜索关键词: '{keyword}'，限制 {limit} 条...")
        
        # 调用 MCP 搜索工具
        # 注意: MCP search_feeds 只支持 keyword 和 filters 参数，不支持 limit
        result = self._call_mcp_tool("search_feeds", {
            "keyword": keyword
        })
        
        # 解析返回结果
        content = result.get('content', [])
        if not content:
            print("⚠️  未获取到搜索结果")
            return []
        
        # 提取文本内容
        text_content = content[0].get('text', '{}')
        
        try:
            data = json.loads(text_content)
            # 返回的数据结构是 {"feeds": [...], "count": N}
            if isinstance(data, dict) and 'feeds' in data:
                notes = data['feeds']
            elif isinstance(data, list):
                notes = data
            else:
                notes = []
            print(f"✅ 成功获取 {len(notes)} 条笔记")
            
            # 保存原始数据
            self.save_data(notes, f"search_{keyword}", "json")
            
            return notes
            
        except json.JSONDecodeError as e:
            print(f"❌ 解析搜索结果失败: {e}")
            return []
    
    def get_feed_list(self, limit: int = 20) -> List[Dict[str, Any]]:
        """
        获取推荐 Feed 列表
        
        Args:
            limit: 获取数量
            
        Returns:
            推荐笔记列表
        """
        print(f"📱 正在获取推荐列表，限制 {limit} 条...")
        
        # 注意: MCP list_feeds 不接受任何参数
        result = self._call_mcp_tool("list_feeds", {})
        
        content = result.get('content', [])
        if not content:
            print("⚠️  未获取到推荐列表")
            return []
        
        text_content = content[0].get('text', '{}')
        
        try:
            data = json.loads(text_content)
            # 返回的数据结构可能是 {"feeds": [...], "count": N} 或直接是列表
            if isinstance(data, dict) and 'feeds' in data:
                notes = data['feeds']
            elif isinstance(data, list):
                notes = data
            else:
                notes = []
            print(f"✅ 成功获取 {len(notes)} 条推荐")
            
            # 保存原始数据
            self.save_data(notes, "feed_list", "json")
            
            return notes
            
        except json.JSONDecodeError as e:
            print(f"❌ 解析推荐列表失败: {e}")
            return []
    
    def extract_note_ids(self, notes: List[Dict[str, Any]]) -> List[Dict[str, str]]:
        """
        从笔记列表中提取 ID 和 xsec_token
        
        Args:
            notes: 笔记列表
            
        Returns:
            ID 列表，包含 note_id 和 xsec_token
        """
        ids = []
        for note in notes:
            note_id = note.get('id') or note.get('note_id')
            xsec_token = note.get('xsec_token')
            
            if note_id and xsec_token:
                ids.append({
                    'note_id': note_id,
                    'xsec_token': xsec_token,
                    'title': note.get('title', ''),
                    'likes': note.get('likes', 0),
                    'author': note.get('user', {}).get('nickname', '')
                })
        
        print(f"📋 提取到 {len(ids)} 个有效笔记 ID")
        return ids
