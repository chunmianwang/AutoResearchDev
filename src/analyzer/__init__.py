"""
Analyzer Module
分析引擎 - 根据需求分析现有数据，生成新的数据表和统计结果
"""

from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml

from ..config import get_config
from ..db_manager import get_db_manager
from ..data_explorer import get_data_explorer


class Analyzer:
    """分析引擎"""

    def __init__(self):
        self.config = get_config()
        self.db_manager = get_db_manager()
        self.explorer = get_data_explorer()

    def analyze(self, requirement: Dict[str, Any]) -> Dict[str, Any]:
        """执行分析"""
        project_id = requirement['project_id']

        # 获取数据可用性评估
        data_eval = requirement.get('data_availability', {})
        matched_tables = data_eval.get('matched_tables', [])

        if not matched_tables:
            return {
                'status': 'failed',
                'reason': 'insufficient_data',
                'message': '现有数据无法满足需求'
            }

        # 执行数据分析
        analysis_results = []
        for table_name in matched_tables:
            result = self._analyze_table(table_name, requirement)
            analysis_results.append(result)

        # 生成新表结构
        new_tables = self._generate_new_tables(analysis_results, requirement)

        # 保存分析结果
        self._save_analysis(project_id, {
            'requirement': requirement,
            'analysis_results': analysis_results,
            'new_tables': new_tables,
            'analyzed_at': datetime.now().isoformat()
        })

        return {
            'status': 'success',
            'project_id': project_id,
            'analysis_results': analysis_results,
            'new_tables': new_tables
        }

    def _analyze_table(self, table_name: str, requirement: Dict[str, Any]) -> Dict[str, Any]:
        """分析单个表"""
        # 获取表元数据
        table_meta = self.explorer.get_table_metadata(table_name)

        # 获取表数据
        sample = self.db_manager.get_table_sample(table_name, limit=100)

        return {
            'source_table': table_name,
            'metadata': table_meta,
            'sample_data': sample,
            'record_count': self.db_manager.get_table_count(table_name),
            'analysis': self._perform_analysis(sample, table_meta)
        }

    def _perform_analysis(self, sample_data: List[Dict], metadata: Optional[Dict]) -> Dict:
        """执行具体分析"""
        if not sample_data:
            return {}

        # 简单统计分析
        columns = list(sample_data[0].keys()) if sample_data else []
        analysis = {
            'column_count': len(columns),
            'columns': columns,
            'numeric_columns': [],
            'text_columns': []
        }

        # 识别数值列和文本列
        for col in columns:
            values = [row.get(col) for row in sample_data if row.get(col) is not None]
            if values and all(isinstance(v, (int, float)) for v in values):
                analysis['numeric_columns'].append({
                    'name': col,
                    'min': min(values),
                    'max': max(values),
                    'avg': sum(values) / len(values)
                })
            else:
                analysis['text_columns'].append(col)

        return analysis

    def _generate_new_tables(self, analysis_results: List[Dict], requirement: Dict[str, Any]) -> List[Dict[str, Any]]:
        """生成新的数据表结构"""
        project_id = requirement['project_id']
        project_name = requirement['project_name']

        new_tables = []

        # 为每个分析结果生成汇总表
        for result in analysis_results:
            table_name = f"{project_id}_{result['source_table']}_summary"
            new_table = {
                'name': table_name,
                'description': f"{project_name} - {result['source_table']}分析汇总",
                'source': result['source_table'],
                'columns': []
            }

            # 添加统计列
            analysis = result.get('analysis', {})
            for num_col in analysis.get('numeric_columns', []):
                new_table['columns'].append({
                    'name': f"{num_col['name']}_sum",
                    'type': 'REAL',
                    'description': f"{num_col['name']}求和"
                })
                new_table['columns'].append({
                    'name': f"{num_col['name']}_avg",
                    'type': 'REAL',
                    'description': f"{num_col['name']}平均值"
                })

            new_tables.append(new_table)

        return new_tables

    def _save_analysis(self, project_id: str, analysis_data: Dict[str, Any]):
        """保存分析结果"""
        analysis_dir = self.config.get_research_dir(project_id) / "analysis"
        analysis_dir.mkdir(parents=True, exist_ok=True)

        analysis_file = analysis_dir / "analysis.yaml"

        with open(analysis_file, 'w', encoding='utf-8') as f:
            yaml.dump(analysis_data, f, allow_unicode=True, default_flow_style=False)

    def get_analysis(self, project_id: str) -> Optional[Dict[str, Any]]:
        """获取分析结果"""
        analysis_file = self.config.get_research_dir(project_id) / "analysis" / "analysis.yaml"
        if analysis_file.exists():
            with open(analysis_file, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        return None


# 全局分析器实例
_analyzer: Optional[Analyzer] = None


def get_analyzer() -> Analyzer:
    """获取分析器实例"""
    global _analyzer
    if _analyzer is None:
        _analyzer = Analyzer()
    return _analyzer