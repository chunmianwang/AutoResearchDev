"""
Requirement Handler Module
需求处理器 - 解析用户需求、查重检测、评估数据
"""

import hashlib
import re
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import yaml

from ..config import get_config


class RequirementHandler:
    """需求处理器"""

    def __init__(self):
        self.config = get_config()
        self._requirements_cache: List[Dict] = []

    def load_requirements(self) -> List[Dict[str, Any]]:
        """加载所有用户需求"""
        requirements_dir = self.config.base_path / "data" / "user_requirements"
        requirements_dir.mkdir(parents=True, exist_ok=True)

        requirements = []
        for req_file in requirements_dir.glob("*.yaml"):
            with open(req_file, 'r', encoding='utf-8') as f:
                req = yaml.safe_load(f)
                if req:
                    requirements.append(req)

        self._requirements_cache = requirements
        return requirements

    def parse_requirement(self, text: str, project_name: str = "") -> Dict[str, Any]:
        """解析用户对话形式的需求"""
        # 生成需求ID
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        req_id = f"REQ_{timestamp}"

        # 提取项目名
        if not project_name:
            # 简单从需求文本中提取关键词作为项目名
            project_name = self._extract_project_name(text)

        # 生成项目ID
        project_id = self._generate_project_id(project_name)

        requirement = {
            'id': req_id,
            'project_id': project_id,
            'project_name': project_name,
            'raw_text': text,
            'parsed': {
                'goal': self._extract_goal(text),
                'keywords': self._extract_keywords(text),
                'data_requirements': self._extract_data_needs(text),
            },
            'status': 'pending',  # pending, analyzing, completed
            'created_at': datetime.now().isoformat(),
            'data_availability': None,
            'duplicate_of': None
        }

        return requirement

    def check_duplicate(self, requirement: Dict[str, Any]) -> Optional[str]:
        """查重检测 - 检查是否与现有需求重复"""
        existing = self.load_requirements()

        # 简单关键词匹配
        new_keywords = set(requirement['parsed']['keywords'])
        for req in existing:
            existing_keywords = set(req.get('parsed', {}).get('keywords', []))
            overlap = new_keywords & existing_keywords
            if len(overlap) >= len(new_keywords) * 0.7:  # 70% 关键词重叠
                return req.get('project_id')

        return None

    def evaluate_data_availability(self, requirement: Dict[str, Any]) -> Dict[str, Any]:
        """评估现有数据是否满足需求"""
        # 读取catalog.yaml获取现有数据表
        catalog_file = self.config.get_catalog_file()
        available_tables = []

        if catalog_file.exists():
            with open(catalog_file, 'r', encoding='utf-8') as f:
                catalog = yaml.safe_load(f)
                available_tables = catalog.get('tables', [])

        # 分析需求需要的数据
        needed = requirement.get('parsed', {}).get('data_requirements', [])

        # 简单匹配：检查现有表是否包含需要的关键词
        matched_tables = []
        for table in available_tables:
            table_name = table.get('name', '').lower()
            table_desc = table.get('description', '').lower()
            for need in needed:
                if need.lower() in table_name or need.lower() in table_desc:
                    matched_tables.append(table['name'])
                    break

        return {
            'available': len(matched_tables) > 0,
            'matched_tables': matched_tables,
            'all_tables': [t['name'] for t in available_tables],
            'recommendation': 'can_develop' if matched_tables else 'insufficient_data'
        }

    def save_requirement(self, requirement: Dict[str, Any]):
        """保存用户需求到文件"""
        requirements_dir = self.config.base_path / "data" / "user_requirements"
        requirements_dir.mkdir(parents=True, exist_ok=True)

        # 使用项目ID作为文件名
        filename = f"{requirement['created_at'].replace(':', '').replace('-', '')}_{requirement['project_id']}.yaml"
        req_file = requirements_dir / filename

        with open(req_file, 'w', encoding='utf-8') as f:
            yaml.dump(requirement, f, allow_unicode=True, default_flow_style=False)

    def create_research_project(self, requirement: Dict[str, Any]) -> Path:
        """创建研究项目目录"""
        project_id = requirement['project_id']
        project_dir = self.config.get_research_dir(project_id)
        project_dir.mkdir(parents=True, exist_ok=True)

        # 创建子目录
        (project_dir / "src").mkdir(exist_ok=True)
        (project_dir / "output").mkdir(exist_ok=True)
        (project_dir / "analysis").mkdir(exist_ok=True)

        return project_dir

    def _extract_project_name(self, text: str) -> str:
        """从需求文本提取项目名"""
        # 简单策略：取前5个词
        words = re.findall(r'[\w]+', text)
        return '_'.join(words[:3]) if words else 'new_project'

    def _generate_project_id(self, project_name: str) -> str:
        """生成项目ID"""
        existing = self.load_requirements()
        prefix = self.config.project_config.research.get('id_prefix', 'P')
        padding = self.config.project_config.research.get('id_padding', 3)

        # 计算下一个ID
        max_id = 0
        for req in existing:
            pid = req.get('project_id', '')
            if pid.startswith(prefix):
                try:
                    num = int(pid[len(prefix):])
                    max_id = max(max_id, num)
                except ValueError:
                    pass

        new_num = max_id + 1
        return f"{prefix}{str(new_num).zfill(padding)}_{project_name}"

    def _extract_goal(self, text: str) -> str:
        """提取目标"""
        # 简单处理：取第一句
        sentences = text.split('。')
        return sentences[0] if sentences else text[:100]

    def _extract_keywords(self, text: str) -> List[str]:
        """提取关键词"""
        # 简单分词
        words = re.findall(r'[\w]{2,}', text)
        # 去重并返回
        return list(set(words))[:20]

    def _extract_data_needs(self, text: str) -> List[str]:
        """提取数据需求"""
        # 查找可能的数据库表名或数据关键词
        keywords = self._extract_keywords(text)
        # 过滤常见的非数据词汇
        stop_words = {'开发', '实现', '功能', '系统', '程序', '需要', '希望', '可以'}
        return [w for w in keywords if w not in stop_words]


# 全局需求处理器
_handler: Optional[RequirementHandler] = None


def get_requirement_handler() -> RequirementHandler:
    """获取需求处理器实例"""
    global _handler
    if _handler is None:
        _handler = RequirementHandler()
    return _handler