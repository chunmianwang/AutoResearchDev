"""
Data Explorer Module
数据探索器 - 自动探索数据库表结构并生成描述
"""

from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional
import yaml

from ..config import get_config
from ..db_manager import get_db_manager


class DataExplorer:
    """数据探索器"""

    def __init__(self):
        self.config = get_config()
        self.db_manager = get_db_manager()

    def explore_all_tables(self) -> List[Dict[str, Any]]:
        """探索所有数据库表"""
        table_names = self.db_manager.get_sql_tables()
        results = []

        for table_name in table_names:
            table_info = self.explore_table(table_name)
            results.append(table_info)
            self._save_table_metadata(table_info)

        # 更新总表
        self._update_catalog(results)
        return results

    def explore_table(self, table_name: str) -> Dict[str, Any]:
        """探索单个表"""
        columns = self.db_manager.get_table_columns(table_name)
        record_count = self.db_manager.get_table_count(table_name)
        sample_data = self.db_manager.get_table_sample(table_name, limit=5)

        # 计算统计信息
        statistics = self._calculate_statistics(columns, record_count)

        table_info = {
            'table_name': table_name,
            'full_name': table_name.replace('_', ' ').title(),
            'source': {
                'database_type': 'sqlite',
                'database_name': 'autoresearchdev.db',
            },
            'schema': {
                'fields': columns
            },
            'statistics': statistics,
            'sample': sample_data[:3] if sample_data else [],
            'created_by': 'system',
            'created_at': datetime.now().strftime('%Y-%m-%d'),
            'purpose': ''
        }

        return table_info

    def _calculate_statistics(self, columns: List[Dict], record_count: int) -> Dict:
        """计算统计信息"""
        return {
            'total_records': record_count,
            'field_count': len(columns),
            'storage_size_estimate': f"{record_count * len(columns) * 10 / 1024:.2f}KB"
        }

    def _save_table_metadata(self, table_info: Dict[str, Any]):
        """保存表元数据到文件"""
        tables_dir = self.config.get_tables_dir()
        tables_dir.mkdir(parents=True, exist_ok=True)

        table_file = tables_dir / f"{table_info['table_name']}.yaml"

        with open(table_file, 'w', encoding='utf-8') as f:
            yaml.dump(table_info, f, allow_unicode=True, default_flow_style=False)

    def _update_catalog(self, tables: List[Dict[str, Any]]):
        """更新总表catalog.yaml"""
        catalog_file = self.config.get_catalog_file()
        catalog_file.parent.mkdir(parents=True, exist_ok=True)

        # 读取现有catalog或创建新的
        if catalog_file.exists():
            with open(catalog_file, 'r', encoding='utf-8') as f:
                catalog = yaml.safe_load(f) or {}
        else:
            catalog = {'version': '1.0', 'tables': []}

        # 更新catalog
        catalog['updated_at'] = datetime.now().isoformat()

        # 获取现有表名
        existing_tables = {t['name'] for t in catalog.get('tables', [])}

        # 添加新表
        for table in tables:
            table_entry = {
                'name': table['table_name'],
                'source': table['source']['database_type'],
                'database': table['source']['database_name'],
                'description': table.get('purpose', ''),
                'record_count': table['statistics']['total_records'],
                'fields': [{'name': f['name'], 'type': f['type']} for f in table['schema']['fields']],
                'created_by': table['created_by'],
                'created_at': table['created_at']
            }

            if table['table_name'] not in existing_tables:
                catalog['tables'].append(table_entry)

        # 写入catalog
        with open(catalog_file, 'w', encoding='utf-8') as f:
            yaml.dump(catalog, f, allow_unicode=True, default_flow_style=False)

    def get_catalog(self) -> Dict[str, Any]:
        """获取总表信息"""
        catalog_file = self.config.get_catalog_file()
        if catalog_file.exists():
            with open(catalog_file, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f) or {}
        return {'version': '1.0', 'tables': []}

    def get_table_metadata(self, table_name: str) -> Optional[Dict[str, Any]]:
        """获取指定表的元数据"""
        table_file = self.config.get_tables_dir() / f"{table_name}.yaml"
        if table_file.exists():
            with open(table_file, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        return None


# 全局数据探索器实例
_explorer: Optional[DataExplorer] = None


def get_data_explorer() -> DataExplorer:
    """获取数据探索器实例"""
    global _explorer
    if _explorer is None:
        _explorer = DataExplorer()
    return _explorer