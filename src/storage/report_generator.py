"""
报告生成器 - 生成可视化分析报告
"""
import os
import json
from typing import Dict, Any, List
from datetime import datetime
from pathlib import Path


class ReportGenerator:
    """分析报告生成器"""
    
    def __init__(self, output_dir: str = None):
        """
        初始化生成器
        
        Args:
            output_dir: 报告输出目录
        """
        if output_dir is None:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.dirname(os.path.dirname(current_dir))
            output_dir = os.path.join(project_root, 'data', 'reports')
        
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
    
    def generate_trending_report(
        self, 
        analysis: Dict[str, Any],
        keyword: str
    ) -> str:
        """
        生成趋势分析报告
        
        Args:
            analysis: 趋势分析结果
            keyword: 关键词
            
        Returns:
            报告文件路径
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"trending_{keyword}_{timestamp}.md"
        filepath = os.path.join(self.output_dir, filename)
        
        md = []
        md.append(f"# 📈 小红书趋势分析报告：{keyword}")
        md.append(f"\n**分析时间**: {analysis.get('分析时间', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))}")
        md.append(f"**关键词**: {keyword}\n")
        
        # 基础统计
        md.append("## 📊 基础统计\n")
        stats = analysis.get('基础统计', {})
        md.append(f"- **样本数量**: {stats.get('样本数量', 0)} 篇")
        md.append(f"- **总点赞**: {stats.get('总点赞', 0):,}")
        md.append(f"- **总收藏**: {stats.get('总收藏', 0):,}")
        md.append(f"- **总评论**: {stats.get('总评论', 0):,}")
        md.append(f"- **平均点赞**: {stats.get('平均点赞', 0)}")
        md.append(f"- **平均收藏**: {stats.get('平均收藏', 0)}\n")
        
        # 内容类型分布
        md.append("## 📱 内容类型分布\n")
        type_dist = analysis.get('内容类型分布', {})
        for type_name, count in type_dist.items():
            md.append(f"- **{type_name}**: {count} 篇")
        md.append("")
        
        # 热门标签
        md.append("## 🏷️ 热门标签 Top15\n")
        md.append("| 排名 | 标签 | 出现次数 |")
        md.append("|------|------|----------|")
        for i, tag_info in enumerate(analysis.get('热门标签Top15', []), 1):
            md.append(f"| {i} | {tag_info.get('标签', '')} | {tag_info.get('出现次数', 0)} |")
        md.append("")
        
        # 爆款统计
        md.append("## 🔥 爆款统计\n")
        md.append(f"- **爆款笔记数**: {analysis.get('爆款笔记数量', 0)} 篇")
        md.append(f"- **爆款率**: {analysis.get('爆款率', '0%')}\n")
        
        # 高互动笔记
        md.append("## ⭐ 高互动笔记 Top10\n")
        md.append("| 排名 | 标题 | 点赞 | 收藏 | 评论 | 作者 | 用户ID | xsec_token |")
        md.append("|------|------|------|------|------|------|--------|------------|")
        for i, note in enumerate(analysis.get('高互动笔记Top10', []), 1):
            title = note.get('标题', '')[:25] + '...' if len(note.get('标题', '')) > 25 else note.get('标题', '')
            user_id = note.get('用户ID', '')
            xsec_token = note.get('xsec_token', '')
            # 截断显示但保留完整数据
            user_id_display = user_id[:15] + '...' if len(user_id) > 15 else user_id
            xsec_display = xsec_token[:20] + '...' if len(xsec_token) > 20 else xsec_token
            md.append(f"| {i} | {title} | {note.get('点赞', 0)} | {note.get('收藏', 0)} | {note.get('评论', 0)} | {note.get('作者', '')[:8]} | `{user_id_display}` | `{xsec_display}` |")
        md.append("")
        
        # 添加完整数据表格（可折叠）
        md.append("<details>")
        md.append("<summary>📋 点击查看完整用户ID和xsec_token（用于竞品分析）</summary>")
        md.append("")
        md.append("| 排名 | 用户ID | xsec_token |")
        md.append("|------|--------|------------|")
        for i, note in enumerate(analysis.get('高互动笔记Top10', []), 1):
            user_id = note.get('用户ID', '')
            xsec_token = note.get('xsec_token', '')
            md.append(f"| {i} | `{user_id}` | `{xsec_token}` |")
        md.append("")
        md.append("</details>")
        md.append("")
        
        # 趋势洞察
        md.append("## 💡 趋势洞察\n")
        for insight in analysis.get('内容趋势洞察', []):
            md.append(f"- {insight}")
        md.append("")
        
        # 内容创意建议
        if '内容创意' in analysis:
            md.append("## ✨ 内容创意建议\n")
            for i, idea in enumerate(analysis.get('内容创意', []), 1):
                md.append(f"### 创意 {i}")
                md.append(f"- **方向**: {idea.get('创意方向', '')}")
                md.append(f"- **建议**: {idea.get('建议', '')}")
                md.append(f"- **预期效果**: {idea.get('预期效果', '')}\n")
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write('\n'.join(md))
        
        print(f"📝 趋势报告已生成: {filepath}")
        return filepath
    
    def generate_competitor_report(
        self, 
        analysis: Dict[str, Any]
    ) -> str:
        """
        生成竞品分析报告
        
        Args:
            analysis: 竞品分析结果
            
        Returns:
            报告文件路径
        """
        nickname = analysis.get('基础信息', {}).get('昵称', 'unknown')
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"competitor_{nickname}_{timestamp}.md"
        filepath = os.path.join(self.output_dir, filename)
        
        md = []
        md.append(f"# 👤 竞品分析报告：{nickname}")
        md.append(f"\n**分析时间**: {analysis.get('分析时间', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))}\n")
        
        # 基础信息
        md.append("## 📋 基础信息\n")
        basic = analysis.get('基础信息', {})
        for key, value in basic.items():
            md.append(f"- **{key}**: {value}")
        md.append("")
        
        # 数据统计
        md.append("## 📊 数据统计\n")
        stats = analysis.get('数据统计', {})
        for key, value in stats.items():
            md.append(f"- **{key}**: {value}")
        md.append("")
        
        # 笔记分析
        md.append("## 📝 笔记分析\n")
        notes = analysis.get('笔记分析', {})
        for key, value in notes.items():
            if key != '最佳表现笔记Top5':
                md.append(f"- **{key}**: {value}")
        
        md.append("\n### 最佳表现笔记 Top5\n")
        md.append("| 排名 | 标题 | 点赞 | 类型 |")
        md.append("|------|------|------|------|")
        for i, note in enumerate(notes.get('最佳表现笔记Top5', []), 1):
            title = note.get('标题', '')[:35] + '...' if len(note.get('标题', '')) > 35 else note.get('标题', '')
            md.append(f"| {i} | {title} | {note.get('点赞', 0)} | {note.get('类型', '')} |")
        md.append("")
        
        # 内容策略
        md.append("## 🎯 内容策略\n")
        strategy = analysis.get('内容策略', {})
        for key, value in strategy.items():
            if isinstance(value, dict):
                md.append(f"### {key}")
                for k, v in value.items():
                    md.append(f"- **{k}**: {v}")
            else:
                md.append(f"- **{key}**: {value}")
            md.append("")
        
        # 可借鉴点
        md.append("## 💡 可借鉴点\n")
        for item in analysis.get('可借鉴点', []):
            md.append(f"### {item.get('方面', '')}")
            md.append(f"- **观察**: {item.get('观察', '')}")
            md.append(f"- **可借鉴**: {item.get('可借鉴', '')}\n")
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write('\n'.join(md))
        
        print(f"📝 竞品报告已生成: {filepath}")
        return filepath
    
    def generate_viral_report(
        self, 
        analysis: Dict[str, Any],
        keyword: str
    ) -> str:
        """
        生成爆款分析报告
        
        Args:
            analysis: 爆款分析结果
            keyword: 关键词
            
        Returns:
            报告文件路径
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"viral_{keyword}_{timestamp}.md"
        filepath = os.path.join(self.output_dir, filename)
        
        md = []
        md.append(f"# 🔥 小红书爆款分析报告：{keyword}")
        md.append(f"\n**分析时间**: {analysis.get('分析时间', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))}")
        md.append(f"**关键词**: {keyword}\n")
        
        # 概览
        md.append("## 📊 数据概览\n")
        md.append(f"- **样本总数**: {analysis.get('样本总数', 0)} 篇")
        md.append(f"- **爆款数量**: {analysis.get('爆款数量', 0)} 篇")
        md.append(f"- **爆款率**: {analysis.get('爆款率', '0%')}\n")
        
        # 爆款等级分布
        md.append("## 📈 爆款等级分布\n")
        level_dist = analysis.get('爆款等级分布', {})
        for level, count in level_dist.items():
            md.append(f"- **{level}**: {count} 篇")
        md.append("")
        
        # 爆款列表
        md.append("## 🏆 爆款列表\n")
        md.append("| 排名 | 标题 | 等级 | 点赞 |")
        md.append("|------|------|------|------|")
        for i, note in enumerate(analysis.get('爆款列表', []), 1):
            title = note.get('标题', '')[:35] + '...' if len(note.get('标题', '')) > 35 else note.get('标题', '')
            md.append(f"| {i} | {title} | {note.get('等级', '')} | {note.get('点赞', 0)} |")
        md.append("")
        
        # 共同成功因素
        md.append("## ✅ 共同成功因素\n")
        md.append("| 排名 | 因素 | 出现次数 |")
        md.append("|------|------|----------|")
        for i, factor in enumerate(analysis.get('共同成功因素', []), 1):
            md.append(f"| {i} | {factor.get('因素', '')} | {factor.get('出现次数', 0)} |")
        md.append("")
        
        # 可复用套路
        md.append("## 🎯 可复用套路汇总\n")
        for i, pattern in enumerate(analysis.get('可复用套路汇总', []), 1):
            md.append(f"### 套路 {i}: {pattern.get('类型', '')}")
            md.append(f"- **模板**: {pattern.get('模板', '')}")
            md.append(f"- **示例**: {pattern.get('示例', '')}")
            md.append(f"- **适用场景**: {pattern.get('适用', '')}\n")
        
        # 详细分析
        if '详细分析' in analysis:
            md.append("## 📖 详细分析\n")
            for i, detail in enumerate(analysis.get('详细分析', [])[:3], 1):  # 只展示前3篇
                md.append(f"### 爆款 {i}: {detail.get('基础信息', {}).get('标题', '')[:30]}...")
                
                # 标题拆解
                title_analysis = detail.get('标题拆解', {})
                md.append(f"\n**标题特征**: {', '.join(title_analysis.get('特征', []))}")
                md.append(f"**标题结构**: {title_analysis.get('结构', '')}")
                
                # 成功因素
                md.append(f"\n**成功因素**:")
                for factor in detail.get('成功因素', [])[:3]:
                    md.append(f"- {factor}")
                md.append("")
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write('\n'.join(md))
        
        print(f"📝 爆款报告已生成: {filepath}")
        return filepath
    
    def generate_review_report(
        self, 
        analysis: Dict[str, Any]
    ) -> str:
        """
        生成运营复盘报告
        
        Args:
            analysis: 运营分析结果
            
        Returns:
            报告文件路径
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"review_{timestamp}.md"
        filepath = os.path.join(self.output_dir, filename)
        
        md = []
        md.append("# 📋 小红书运营复盘报告")
        md.append(f"\n**分析时间**: {analysis.get('分析时间', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))}\n")
        
        # 账号概览
        md.append("## 👤 账号概览\n")
        overview = analysis.get('账号概览', {})
        for key, value in overview.items():
            md.append(f"- **{key}**: {value}")
        md.append("")
        
        # 数据总览
        md.append("## 📊 数据总览\n")
        stats = analysis.get('数据总览', {})
        for key, value in stats.items():
            md.append(f"- **{key}**: {value}")
        md.append("")
        
        # 内容表现
        md.append("## 📝 内容表现\n")
        content = analysis.get('内容表现', {})
        for key, value in content.items():
            if key != '最佳笔记':
                md.append(f"- **{key}**: {value}")
        
        if '最佳笔记' in content:
            md.append("\n### 最佳表现笔记\n")
            for note in content.get('最佳笔记', []):
                md.append(f"- **{note.get('标题', '')}**: 点赞 {note.get('点赞', 0)}")
        md.append("")
        
        # 问题诊断
        if '问题诊断' in analysis:
            md.append("## ⚠️ 问题诊断\n")
            for issue in analysis.get('问题诊断', []):
                md.append(f"- **{issue.get('问题', '')}**: {issue.get('建议', '')}")
            md.append("")
        
        # 优化建议
        md.append("## 💡 优化建议\n")
        for suggestion in analysis.get('优化建议', []):
            md.append(f"- {suggestion}")
        md.append("")
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write('\n'.join(md))
        
        print(f"📝 复盘报告已生成: {filepath}")
        return filepath
