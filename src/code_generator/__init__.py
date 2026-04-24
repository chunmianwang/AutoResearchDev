"""
Code Generator Module
代码生成器 - 根据分析结果生成处理脚本和Web界面代码
"""

from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from ..config import get_config
from ..db_manager import get_db_manager
from ..analyzer import get_analyzer


class CodeGenerator:
    """代码生成器"""

    def __init__(self):
        self.config = get_config()
        self.db_manager = get_db_manager()
        self.analyzer = get_analyzer()

    def generate(self, project_id: str, requirement: Dict[str, Any]) -> Dict[str, Any]:
        """生成代码"""
        # 获取分析结果
        analysis = self.analyzer.get_analysis(project_id)
        if not analysis:
            return {'status': 'failed', 'message': 'No analysis found'}

        new_tables = analysis.get('new_tables', [])

        # 创建数据库表
        created_tables = []
        for table in new_tables:
            self._create_table(table)
            created_tables.append(table['name'])

        # 生成Python处理脚本
        scripts = self._generate_scripts(project_id, analysis)

        # 生成Web界面代码
        web_code = self._generate_web_code(project_id, analysis)

        return {
            'status': 'success',
            'project_id': project_id,
            'created_tables': created_tables,
            'scripts': scripts,
            'web_code': web_code
        }

    def _create_table(self, table_def: Dict[str, Any]):
        """创建数据库表"""
        table_name = table_def['name']
        columns = table_def.get('columns', [])

        if columns:
            # 构建列定义
            col_defs = []
            for col in columns:
                col_type = col.get('type', 'TEXT')
                col_defs.append(f"{col['name']} {col_type}")

            # 添加主键
            col_defs.append("id INTEGER PRIMARY KEY AUTOINCREMENT")

            create_sql = f"CREATE TABLE IF NOT EXISTS {table_name} ({', '.join(col_defs)})"
            self.db_manager.execute_sql(create_sql)

    def _generate_scripts(self, project_id: str, analysis: Dict) -> List[Dict[str, str]]:
        """生成Python脚本"""
        scripts = []

        # 主处理脚本
        main_script = f'''"""
{project_id} - Data Processing Script
自动生成的分析处理脚本
"""

import sys
sys.path.insert(0, '{self.config.base_path}')

from src.db_manager import get_db_manager
from src.data_explorer import get_data_explorer


def process():
    db = get_db_manager()
    explorer = get_data_explorer()

    # 获取分析结果
    analysis = {analysis}

    print("Processing complete")


if __name__ == "__main__":
    process()
'''
        scripts.append({
            'name': 'process.py',
            'content': main_script
        })

        return scripts

    def _generate_web_code(self, project_id: str, analysis: Dict) -> Dict[str, str]:
        """生成Web界面代码"""
        new_tables = analysis.get('new_tables', [])

        # 生成React组件
        component_code = self._generate_react_component(project_id, new_tables)

        # 生成后端API
        api_code = self._generate_api_routes(project_id, new_tables)

        return {
            'component': component_code,
            'api': api_code
        }

    def _generate_react_component(self, project_id: str, tables: List[Dict]) -> str:
        """生成React组件"""
        table_options = '\n'.join([
            f"        {{ value: '{t['name']}', label: '{t['description']}' }}"
            for t in tables
        ])

        return f'''// {project_id} 页面组件 - 自动生成
import React, {{ useState, useEffect }} from 'react';
import {{ Table, Card, Select, Button }} from 'antd';

const {project_id.replace('-', '_')}Page = () => {{
  const [data, setData] = useState([]);
  const [loading, setLoading] = useState(false);
  const [selectedTable, setSelectedTable] = useState(null);

  const tableOptions = [
{table_options}
  ];

  useEffect(() => {{
    if (selectedTable) {{
      fetchData();
    }}
  }}, [selectedTable]);

  const fetchData = async () => {{
    setLoading(true);
    try {{
      const response = await fetch(\`/api/${{project_id}}/\${{selectedTable}}\`);
      const result = await response.json();
      setData(result.data || []);
    }} catch (error) {{
      console.error('Error:', error);
    }}
    setLoading(false);
  }};

  return (
    <div className="page-container">
      <Card title="{project_id}">
        <div style={{{{ marginBottom: 16 }}}}>
          <Select
            placeholder="选择数据表"
            style={{{{ width: 200 }}}}
            value={selectedTable}
            onChange={setSelectedTable}
            options={tableOptions}
          />
          <Button onClick={fetchData} style={{{{ marginLeft: 8 }}}}>
            刷新数据
          </Button>
        </div>
        <Table
          dataSource={data}
          loading={loading}
          rowKey="id"
        />
      </Card>
    </div>
  );
}};

export default {project_id.replace('-', '_')}Page;
'''

    def _generate_api_routes(self, project_id: str, tables: List[Dict]) -> str:
        """生成API路由"""
        return f'''# {project_id} API 路由 - 自动生成
from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any

router = APIRouter(prefix="/{project_id}", tags=["{project_id}"])

# 表列表
TABLES = {{
{chr(10).join([f'    "{t["name"]}": "{t["description"]}",' for t in tables])}
}}

@router.get("/tables")
async def get_tables() -> Dict[str, Any]:
    """获取可用表"""
    return {{"tables": list(TABLES.keys())}}


@router.get("/{{table_name}}")
async def get_table_data(table_name: str, limit: int = 100) -> Dict[str, Any]:
    """获取表数据"""
    # TODO: 实现数据库查询
    return {{"data": [], "total": 0}}
'''

    def save_scripts(self, project_id: str, scripts: List[Dict[str, str]]):
        """保存脚本到文件"""
        src_dir = self.config.get_research_dir(project_id) / "src"
        src_dir.mkdir(parents=True, exist_ok=True)

        for script in scripts:
            script_file = src_dir / script['name']
            with open(script_file, 'w', encoding='utf-8') as f:
                f.write(script['content'])

    def save_web_code(self, project_id: str, web_code: Dict[str, str]):
        """保存Web代码"""
        # 保存React组件
        web_dir = self.config.base_path / "web"
        frontend_dir = web_dir / "frontend" / "src" / "pages" / project_id
        frontend_dir.mkdir(parents=True, exist_ok=True)

        component_file = frontend_dir / "index.tsx"
        with open(component_file, 'w', encoding='utf-8') as f:
            f.write(web_code.get('component', ''))

        # 保存后端API
        backend_dir = web_dir / "backend" / "routes"
        backend_dir.mkdir(parents=True, exist_ok=True)

        api_file = backend_dir / f"{project_id}.py"
        with open(api_file, 'w', encoding='utf-8') as f:
            f.write(web_code.get('api', ''))


# 全局代码生成器实例
_generator: Optional[CodeGenerator] = None


def get_code_generator() -> CodeGenerator:
    """获取代码生成器实例"""
    global _generator
    if _generator is None:
        _generator = CodeGenerator()
    return _generator