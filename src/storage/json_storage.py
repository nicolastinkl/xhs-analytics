"""
JSON 数据存储模块
"""
import json
import os
from typing import Dict, Any, List
from datetime import datetime


class JSONStorage:
    """JSON 数据存储器"""
    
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
    
    def save(
        self, 
        data: Any, 
        filename: str,
        subdir: str = None
    ) -> str:
        """
        保存数据到 JSON
        
        Args:
            data: 要保存的数据
            filename: 文件名（不含扩展名）
            subdir: 子目录
            
        Returns:
            保存的文件路径
        """
        # 确定保存路径
        if subdir:
            save_dir = os.path.join(self.data_dir, subdir)
            os.makedirs(save_dir, exist_ok=True)
        else:
            save_dir = self.data_dir
        
        filepath = os.path.join(save_dir, f"{filename}.json")
        
        # 添加元数据
        wrapped_data = {
            'metadata': {
                'saved_at': datetime.now().isoformat(),
                'data_type': type(data).__name__
            },
            'data': data
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(wrapped_data, f, ensure_ascii=False, indent=2)
        
        print(f"💾 JSON 数据已保存: {filepath}")
        return filepath
    
    def load(self, filename: str, subdir: str = None) -> Any:
        """
        从 JSON 加载数据
        
        Args:
            filename: 文件名（不含扩展名）
            subdir: 子目录
            
        Returns:
            数据内容
        """
        if subdir:
            filepath = os.path.join(self.data_dir, subdir, f"{filename}.json")
        else:
            filepath = os.path.join(self.data_dir, f"{filename}.json")
        
        if not os.path.exists(filepath):
            print(f"⚠️  文件不存在: {filepath}")
            return None
        
        with open(filepath, 'r', encoding='utf-8') as f:
            wrapped_data = json.load(f)
        
        print(f"📂 从 JSON 加载数据: {filepath}")
        return wrapped_data.get('data')
    
    def save_analysis_report(
        self, 
        report: Dict[str, Any], 
        report_type: str,
        identifier: str = None
    ) -> str:
        """
        保存分析报告
        
        Args:
            report: 报告内容
            report_type: 报告类型 (trending/competitor/viral/review)
            identifier: 标识符（如关键词、用户ID等）
            
        Returns:
            保存的文件路径
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        if identifier:
            filename = f"{report_type}_{identifier}_{timestamp}"
        else:
            filename = f"{report_type}_{timestamp}"
        
        # 保存到 reports 子目录
        return self.save(report, filename, subdir='reports')
    
    def list_reports(self, report_type: str = None) -> List[Dict[str, Any]]:
        """
        列出所有报告
        
        Args:
            report_type: 报告类型筛选
            
        Returns:
            报告列表
        """
        reports_dir = os.path.join(self.data_dir, 'reports')
        if not os.path.exists(reports_dir):
            return []
        
        reports = []
        for filename in os.listdir(reports_dir):
            if not filename.endswith('.json'):
                continue
            
            if report_type and not filename.startswith(report_type):
                continue
            
            filepath = os.path.join(reports_dir, filename)
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    reports.append({
                        'filename': filename,
                        'saved_at': data.get('metadata', {}).get('saved_at'),
                        'data_type': data.get('metadata', {}).get('data_type')
                    })
            except Exception:
                pass
        
        # 按时间排序
        reports.sort(key=lambda x: x.get('saved_at', ''), reverse=True)
        
        return reports
    
    def export_to_markdown(
        self, 
        report: Dict[str, Any], 
        filename: str
    ) -> str:
        """
        将报告导出为 Markdown 格式
        
        Args:
            report: 报告内容
            filename: 文件名（不含扩展名）
            
        Returns:
            保存的文件路径
        """
        reports_dir = os.path.join(self.data_dir, '../reports')
        os.makedirs(reports_dir, exist_ok=True)
        
        filepath = os.path.join(reports_dir, f"{filename}.md")
        
        md_content = self._convert_to_markdown(report)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(md_content)
        
        print(f"📝 Markdown 报告已导出: {filepath}")
        return filepath
    
    def _convert_to_markdown(self, data: Any, level: int = 1) -> str:
        """将数据转换为 Markdown 格式"""
        md = []
        
        if isinstance(data, dict):
            for key, value in data.items():
                if isinstance(value, (dict, list)) and value:
                    md.append(f"{'#' * level} {key}\n")
                    md.append(self._convert_to_markdown(value, level + 1))
                else:
                    md.append(f"**{key}**: {value}\n")
        
        elif isinstance(data, list):
            for i, item in enumerate(data):
                if isinstance(item, dict):
                    md.append(f"\n{'#' * level} 项目 {i + 1}\n")
                    md.append(self._convert_to_markdown(item, level + 1))
                else:
                    md.append(f"- {item}\n")
        
        else:
            md.append(f"{data}\n")
        
        return '\n'.join(md)
