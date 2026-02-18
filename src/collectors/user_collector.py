"""
用户数据收集器
"""
import json
from typing import Dict, Any, Optional, List
from .base_collector import BaseCollector


class UserCollector(BaseCollector):
    """小红书用户数据收集器"""
    
    def get_user_profile(
        self, 
        user_id: str, 
        xsec_token: str
    ) -> Optional[Dict[str, Any]]:
        """
        获取用户主页信息
        
        Args:
            user_id: 用户 ID
            xsec_token: 安全 token
            
        Returns:
            用户信息
        """
        print(f"👤 正在获取用户信息: {user_id}")
        
        result = self._call_mcp_tool("user_profile", {
            "user_id": user_id,
            "xsec_token": xsec_token
        })
        
        content = result.get('content', [])
        if not content:
            print(f"⚠️  未获取到用户信息: {user_id}")
            return None
        
        text_content = content[0].get('text', '{}')
        
        try:
            profile = json.loads(text_content)
            print(f"✅ 成功获取用户信息: {profile.get('nickname', user_id)}")
            return profile
            
        except json.JSONDecodeError as e:
            print(f"❌ 解析用户信息失败: {e}")
            return None
    
    def extract_user_stats(self, profile: Dict[str, Any]) -> Dict[str, Any]:
        """
        提取用户统计数据
        
        Args:
            profile: 用户详情
            
        Returns:
            统计数据
        """
        stats = {
            'user_id': profile.get('user_id', ''),
            'nickname': profile.get('nickname', ''),
            'avatar': profile.get('avatar', ''),
            'desc': profile.get('desc', ''),
            
            # 认证信息
            'is_verified': profile.get('is_verified', False),
            'verified_type': profile.get('verified_type', ''),
            
            # 统计数据
            'following': profile.get('following_count', 0),
            'followers': profile.get('followers_count', 0),
            'likes': profile.get('total_liked_count', 0),
            'notes_count': profile.get('notes_count', 0),
            
            # 笔记列表
            'notes': []
        }
        
        # 提取笔记列表
        notes = profile.get('notes', [])
        for note in notes:
            stats['notes'].append({
                'note_id': note.get('id'),
                'title': note.get('title', ''),
                'likes': note.get('likes', 0),
                'collects': note.get('collected_count', 0),
                'comments': note.get('comments_count', 0),
                'time': note.get('time', ''),
                'type': note.get('type', 'normal')
            })
        
        # 计算平均互动
        if stats['notes_count'] > 0:
            total_interact = sum(n['likes'] + n['collects'] + n['comments'] for n in stats['notes'])
            stats['avg_interact_per_note'] = round(total_interact / stats['notes_count'], 2)
        else:
            stats['avg_interact_per_note'] = 0
        
        return stats
    
    def analyze_user_content_strategy(self, profile: Dict[str, Any]) -> Dict[str, Any]:
        """
        分析用户内容策略
        
        Args:
            profile: 用户详情
            
        Returns:
            内容策略分析
        """
        notes = profile.get('notes', [])
        
        if not notes:
            return {}
        
        # 内容类型分布
        type_distribution = {}
        for note in notes:
            note_type = note.get('type', 'normal')
            type_distribution[note_type] = type_distribution.get(note_type, 0) + 1
        
        # 互动表现排序
        top_notes = sorted(
            notes,
            key=lambda x: x.get('likes', 0) + x.get('collected_count', 0),
            reverse=True
        )[:5]
        
        # 发布时间分析（如果有时间数据）
        publish_times = []
        for note in notes:
            time_str = note.get('time', '')
            if time_str:
                publish_times.append(time_str)
        
        strategy = {
            '内容类型分布': type_distribution,
            '爆款笔记Top5': [
                {
                    'title': n.get('title', '')[:30] + '...' if len(n.get('title', '')) > 30 else n.get('title', ''),
                    'likes': n.get('likes', 0),
                    'collects': n.get('collected_count', 0)
                }
                for n in top_notes
            ],
            '平均互动数据': {
                '平均点赞': round(sum(n.get('likes', 0) for n in notes) / len(notes), 2),
                '平均收藏': round(sum(n.get('collected_count', 0) for n in notes) / len(notes), 2),
            },
            '内容更新频率': f"{len(notes)} 篇笔记"
        }
        
        return strategy
