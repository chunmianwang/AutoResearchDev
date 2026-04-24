"""
AutoResearchDev Backend
FastAPI 后端入口
"""

import sys
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import yaml

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.config import get_config
from src.db_manager import get_db_manager
from src.data_explorer import get_data_explorer
from src.requirement_handler import get_requirement_handler
from src.analyzer import get_analyzer
from src.code_generator import get_code_generator

app = FastAPI(
    title="AutoResearchDev API",
    description="自我迭代研究开发系统后端",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

config = get_config()


# Models
class RequirementRequest(BaseModel):
    text: str
    project_name: Optional[str] = None


class ProjectResponse(BaseModel):
    project_id: str
    project_name: str
    status: str
    created_at: str
    tables: Optional[List[str]] = []
    scripts: Optional[List[str]] = []
    analysis: Optional[Dict[str, Any]] = None


# 内存存储项目数据（生产环境应使用数据库）
_projects: Dict[str, Dict[str, Any]] = {}


@app.get("/api/health")
async def health_check():
    return {"status": "ok", "version": "1.0.0"}


@app.get("/api/projects")
async def get_projects() -> List[Dict[str, Any]]:
    """获取所有项目"""
    return list(_projects.values())


@app.get("/api/projects/{project_id}")
async def get_project(project_id: str) -> Dict[str, Any]:
    """获取项目详情"""
    if project_id not in _projects:
        raise HTTPException(status_code=404, detail="Project not found")
    return _projects[project_id]


@app.post("/api/requirements")
async def create_requirement(req: RequirementRequest) -> Dict[str, Any]:
    """创建需求并自动处理"""
    handler = get_requirement_handler()

    # 1. 解析需求
    requirement = handler.parse_requirement(req.text, req.project_name or "")

    # 2. 查重检测
    duplicate = handler.check_duplicate(requirement)
    if duplicate:
        requirement['duplicate_of'] = duplicate

    # 3. 评估数据可用性
    data_eval = handler.evaluate_data_availability(requirement)
    requirement['data_availability'] = data_eval

    # 4. 保存需求
    handler.save_requirement(requirement)
    project_dir = handler.create_research_project(requirement)

    # 5. 如果数据可用，执行分析
    if data_eval['available']:
        requirement['status'] = 'analyzing'

        analyzer = get_analyzer()
        analysis_result = analyzer.analyze(requirement)

        if analysis_result['status'] == 'success':
            # 6. 生成代码
            generator = get_code_generator()
            code_result = generator.generate(requirement['project_id'], requirement)

            # 7. 保存脚本
            if code_result.get('scripts'):
                generator.save_scripts(requirement['project_id'], code_result['scripts'])

            requirement['status'] = 'completed'
            requirement['tables'] = code_result.get('created_tables', [])
            requirement['scripts'] = [s['name'] for s in code_result.get('scripts', [])]
    else:
        requirement['status'] = 'pending'

    # 8. 保存项目信息
    _projects[requirement['project_id']] = {
        'project_id': requirement['project_id'],
        'project_name': requirement['project_name'],
        'status': requirement['status'],
        'created_at': requirement['created_at'],
        'tables': requirement.get('tables', []),
        'scripts': requirement.get('scripts', []),
        'data_availability': data_eval
    }

    return {
        "status": "ok",
        "project": _projects[requirement['project_id']],
        "message": "需求处理完成" if data_eval['available'] else "数据不足，等待补充数据"
    }


@app.get("/api/catalog")
async def get_catalog() -> Dict[str, Any]:
    """获取数据目录"""
    explorer = get_data_explorer()
    catalog = explorer.get_catalog()
    return catalog


@app.post("/api/explore")
async def explore_tables() -> Dict[str, Any]:
    """重新探索数据库表"""
    explorer = get_data_explorer()
    tables = explorer.explore_all_tables()
    return {
        "status": "ok",
        "tables": tables,
        "count": len(tables)
    }


@app.get("/api/tables/{table_name}")
async def get_table_info(table_name: str) -> Dict[str, Any]:
    """获取表详细信息"""
    explorer = get_data_explorer()
    table_meta = explorer.get_table_metadata(table_name)
    if not table_meta:
        raise HTTPException(status_code=404, detail="Table not found")
    return table_meta


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)