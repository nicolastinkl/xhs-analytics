"""
基础数据收集器 - 封装 MCP 工具调用
"""
import json
import subprocess
from typing import Dict, List, Any, Optional
from datetime import datetime
import os
import requests
import uuid
import time


class BaseCollector:
    """小红书数据收集基类"""
    
    def __init__(self, mcp_config_path: str = None):
        """
        初始化收集器
        
        Args:
            mcp_config_path: MCP 配置文件路径，默认使用项目配置
        """
        if mcp_config_path is None:
            # 默认使用项目根目录下的配置
            current_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.dirname(os.path.dirname(current_dir))
            mcp_config_path = os.path.join(project_root, 'config', 'mcp.json')
        
        self.mcp_config_path = mcp_config_path
        self.mcp_url = self._load_mcp_url()
        self.session_id = None
        self.request_count = 0
        self.last_request_time = 0
        
    def _load_mcp_url(self) -> str:
        """从配置文件加载 MCP URL"""
        try:
            with open(self.mcp_config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
                url = config['mcpServers']['xiaohongshu-mcp']['url']
                # 去掉 /mcp 后缀，因为我们会在调用时添加
                return url.replace('/mcp', '')
        except Exception as e:
            print(f"⚠️  加载 MCP 配置失败: {e}")
            # 使用默认地址
            return "http://localhost:18060"
    
    def _rate_limit(self):
        """简单的速率限制 - 避免请求过快"""
        min_interval = 1.5  # 最少间隔 1.5 秒
        current_time = time.time()
        elapsed = current_time - self.last_request_time
        
        if elapsed < min_interval:
            sleep_time = min_interval - elapsed
            print(f"   ⏱️  等待 {sleep_time:.1f}s (限速)...", end=' ')
            time.sleep(sleep_time)
            print("继续")
        
        self.last_request_time = time.time()
        self.request_count += 1
    
    def _init_session(self) -> bool:
        """初始化 MCP 会话"""
        if self.session_id:
            return True
            
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream"
        }
        
        init_payload = {
            "jsonrpc": "2.0",
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "xhs-analytics", "version": "1.0.0"}
            },
            "id": str(uuid.uuid4())
        }
        
        try:
            response = requests.post(
                f"{self.mcp_url}/mcp",
                json=init_payload,
                headers=headers,
                timeout=30
            )
            response.raise_for_status()
            
            result = response.json()
            if 'error' in result:
                print(f"❌ MCP 初始化错误: {result['error']}")
                return False
            
            # 获取 session ID
            self.session_id = response.headers.get('Mcp-Session-Id')
            
            # 发送 initialized 通知
            notify_payload = {
                "jsonrpc": "2.0",
                "method": "notifications/initialized"
            }
            
            headers["Mcp-Session-Id"] = self.session_id
            requests.post(
                f"{self.mcp_url}/mcp",
                json=notify_payload,
                headers=headers,
                timeout=5
            )
            
            return True
            
        except Exception as e:
            print(f"❌ MCP 初始化失败: {e}")
            return False
    
    def _call_mcp_tool(self, tool_name: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        调用 MCP 工具
        
        Args:
            tool_name: 工具名称
            params: 工具参数
            
        Returns:
            工具返回结果
        """
        # 速率限制
        self._rate_limit()
        
        # 确保会话已初始化
        if not self._init_session():
            return {}
        
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "Mcp-Session-Id": self.session_id
        }
        
        tool_payload = {
            "jsonrpc": "2.0",
            "method": "tools/call",
            "params": {
                "name": tool_name,
                "arguments": params
            },
            "id": str(uuid.uuid4())
        }
        
        try:
            response = requests.post(
                f"{self.mcp_url}/mcp",
                json=tool_payload,
                headers=headers,
                timeout=60
            )
            response.raise_for_status()
            result = response.json()
            
            if 'error' in result:
                error_msg = result['error'].get('message', 'Unknown error')
                # 只在非检查登录时显示错误
                if tool_name != 'check_login_status':
                    print(f"❌ MCP 调用错误: {error_msg}")
                    # 检查是否是登录问题
                    if '登录' in error_msg or 'cookie' in error_msg.lower():
                        print("\n⚠️  可能是登录状态过期，请重新运行登录工具:")
                        print("   ./xiaohongshu-login-darwin-arm64")
                return {}
            
            # 检查内容是否包含错误页面
            content = result.get('result', {}).get('content', [])
            if content:
                text = content[0].get('text', '')
                if 'This Page Isn\'t Available' in text or "不可访问" in text:
                    print("\n⚠️  小红书返回了访问限制页面，可能原因：")
                    print("   1. Cookie 已过期，需要重新登录")
                    print("   2. 访问频率过高，被临时限制")
                    print("   3. 账号风控限制")
                    print("\n   建议操作：")
                    print("   - 重新运行 ./xiaohongshu-login-darwin-arm64 登录")
                    print("   - 等待几分钟后重试")
                    print("   - 检查小红书 App 是否正常")
                    return {}
            
            return result.get('result', {})
            
        except requests.exceptions.ConnectionError:
            print(f"❌ 无法连接到 MCP 服务: {self.mcp_url}")
            print("请确保 xiaohongshu-mcp 服务已启动")
            return {}
        except Exception as e:
            print(f"❌ 调用 MCP 工具失败: {e}")
            return {}
    
    def check_login(self) -> bool:
        """检查登录状态"""
        result = self._call_mcp_tool("check_login_status", {})
        
        if not result:
            return False
        
        content = result.get('content', [])
        if not content:
            return False
        
        text_content = content[0].get('text', 'false')
        is_logged_in = text_content.lower() == 'true'
        
        if is_logged_in:
            print("✅ 小红书账号已登录")
        else:
            print("❌ 小红书账号未登录，请先运行登录工具")
            print("   ./xiaohongshu-login-darwin-arm64")
        
        return is_logged_in
    
    def save_data(self, data: Any, filename: str, data_type: str = 'json') -> str:
        """
        保存数据到文件
        
        Args:
            data: 要保存的数据
            filename: 文件名（不含路径）
            data_type: 数据类型 (json/csv)
            
        Returns:
            保存的文件路径
        """
        # 确定保存路径
        current_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(os.path.dirname(current_dir))
        data_dir = os.path.join(project_root, 'data', 'raw')
        os.makedirs(data_dir, exist_ok=True)
        
        # 添加时间戳到文件名
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{filename}_{timestamp}.{data_type}"
        filepath = os.path.join(data_dir, filename)
        
        # 保存数据
        if data_type == 'json':
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        
        print(f"💾 数据已保存: {filepath}")
        return filepath
