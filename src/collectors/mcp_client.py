"""
MCP 客户端 - 兼容 xiaohongshu-mcp 的 SSE 协议
"""
import json
import requests
import uuid
from typing import Dict, Any, Optional


class MCPClient:
    """MCP SSE 客户端"""
    
    def __init__(self, base_url: str = "http://localhost:18060"):
        self.base_url = base_url
        self.mcp_url = f"{base_url}/mcp"
        self.session_id = None
    
    def _get_session(self) -> bool:
        """获取会话 ID"""
        try:
            # 先尝试 GET 获取会话
            response = requests.get(self.mcp_url, timeout=10)
            
            # 检查响应头中是否有 session ID
            if 'Mcp-Session-Id' in response.headers:
                self.session_id = response.headers['Mcp-Session-Id']
                return True
            
            # 或者从响应体中解析
            if response.status_code == 200:
                # 可能需要通过 POST 初始化
                init_payload = {
                    "jsonrpc": "2.0",
                    "method": "initialize",
                    "params": {
                        "protocolVersion": "2024-11-05",
                        "capabilities": {},
                        "clientInfo": {"name": "xhs-analytics", "version": "1.0"}
                    },
                    "id": 1
                }
                
                response = requests.post(
                    self.mcp_url,
                    json=init_payload,
                    headers={"Content-Type": "application/json"},
                    timeout=10
                )
                
                if response.status_code == 200:
                    result = response.json()
                    if 'result' in result:
                        # 发送 initialized 通知
                        notify_payload = {
                            "jsonrpc": "2.0",
                            "method": "notifications/initialized"
                        }
                        requests.post(
                            self.mcp_url,
                            json=notify_payload,
                            headers={"Content-Type": "application/json"},
                            timeout=5
                        )
                        return True
            
            return False
            
        except Exception as e:
            print(f"❌ 获取会话失败: {e}")
            return False
    
    def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """
        调用 MCP 工具
        
        Args:
            tool_name: 工具名称
            arguments: 工具参数
            
        Returns:
            调用结果
        """
        if not self._get_session():
            return {}
        
        payload = {
            "jsonrpc": "2.0",
            "method": "tools/call",
            "params": {
                "name": tool_name,
                "arguments": arguments
            },
            "id": str(uuid.uuid4())
        }
        
        headers = {"Content-Type": "application/json"}
        if self.session_id:
            headers["Mcp-Session-Id"] = self.session_id
        
        try:
            response = requests.post(
                self.mcp_url,
                json=payload,
                headers=headers,
                timeout=60
            )
            response.raise_for_status()
            
            result = response.json()
            
            if 'error' in result:
                print(f"❌ 工具调用错误: {result['error']}")
                return {}
            
            return result.get('result', {})
            
        except Exception as e:
            print(f"❌ 调用工具失败: {e}")
            return {}
    
    def check_login(self) -> bool:
        """检查登录状态"""
        result = self.call_tool("check_login", {})
        
        if not result:
            return False
        
        content = result.get('content', [])
        if not content:
            return False
        
        text = content[0].get('text', 'false')
        return text.lower() == 'true'
