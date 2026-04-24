"""
Web Generator Module
Web界面生成器 - 自动生成完整的Web界面
"""

from pathlib import Path
from typing import Any, Dict, List, Optional

from ..config import get_config


class WebGenerator:
    """Web界面生成器"""

    def __init__(self):
        self.config = get_config()
        self.web_dir = self.config.base_path / "web"

    def init_frontend(self):
        """初始化前端项目"""
        frontend_dir = self.web_dir / "frontend"

        # package.json
        package_json = {
            "name": "autoresearchdev-frontend",
            "version": "1.0.0",
            "type": "module",
            "scripts": {
                "dev": "vite",
                "build": "tsc && vite build",
                "preview": "vite preview"
            },
            "dependencies": {
                "react": "^18.2.0",
                "react-dom": "^18.2.0",
                "react-router-dom": "^6.21.0",
                "antd": "^5.12.0",
                "axios": "^1.6.0"
            },
            "devDependencies": {
                "@types/react": "^18.2.0",
                "@types/react-dom": "^18.2.0",
                "@vitejs/plugin-react": "^4.2.0",
                "typescript": "^5.3.0",
                "vite": "^5.0.0"
            }
        }

        import json
        with open(frontend_dir / "package.json", 'w') as f:
            json.dump(package_json, f, indent=2)

        # vite.config.ts
        vite_config = '''import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 3000,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true
      }
    }
  }
})
'''
        with open(frontend_dir / "vite.config.ts", 'w') as f:
            f.write(vite_config)

        # tsconfig.json
        tsconfig = '''{
  "compilerOptions": {
    "target": "ES2020",
    "useDefineForClassFields": true,
    "lib": ["ES2020", "DOM", "DOM.Iterable"],
    "module": "ESNext",
    "skipLibCheck": true,
    "moduleResolution": "bundler",
    "allowImportingTsExtensions": true,
    "resolveJsonModule": true,
    "isolatedModules": true,
    "noEmit": true,
    "jsx": "react-jsx",
    "strict": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true,
    "noFallthroughCasesInSwitch": true
  },
  "include": ["src"],
  "references": [{ "path": "./tsconfig.node.json" }]
}
'''
        with open(frontend_dir / "tsconfig.json", 'w') as f:
            f.write(tsconfig)

        # 创建src目录结构
        src_dir = frontend_dir / "src"
        (src_dir / "pages").mkdir(parents=True, exist_ok=True)
        (src_dir / "components").mkdir(parents=True, exist_ok=True)
        (src_dir / "api").mkdir(parents=True, exist_ok=True)

        # App.tsx
        app_tsx = '''import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { ConfigProvider } from 'antd';
import zhCN from 'antd/locale/zh_CN';
import Dashboard from './pages/Dashboard';
import Projects from './pages/Projects';
import DataCatalog from './pages/DataCatalog';

const App: React.FC = () => {
  return (
    <ConfigProvider locale={zhCN}>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<Navigate to="/projects" />} />
          <Route path="/projects" element={<Projects />} />
          <Route path="/projects/:id" element={<Dashboard />} />
          <Route path="/data" element={<DataCatalog />} />
        </Routes>
      </BrowserRouter>
    </ConfigProvider>
  );
};

export default App;
'''
        with open(src_dir / "App.tsx", 'w') as f:
            f.write(app_tsx)

        # main.tsx
        main_tsx = '''import React from 'react';
import ReactDOM from 'react-dom/client';
import App from './App';
import './index.css';

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);
'''
        with open(src_dir / "main.tsx", 'w') as f:
            f.write(main_tsx)

        # index.css
        index_css = '''* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
  background: #f0f2f5;
}

.page-container {
  padding: 24px;
}

.header {
  background: #fff;
  padding: 16px 24px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.06);
}

.logo {
  font-size: 20px;
  font-weight: bold;
  color: #1890ff;
}
'''
        with open(src_dir / "index.css", 'w') as f:
            f.write(index_css)

        # index.html
        index_html = '''<!DOCTYPE html>
<html lang="zh-CN">
  <head>
    <meta charset="UTF-8" />
    <link rel="icon" type="image/svg+xml" href="/vite.svg" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>AutoResearchDev</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.tsx"></script>
  </body>
</html>
'''
        with open(frontend_dir / "index.html", 'w') as f:
            f.write(index_html)

        # 基础页面
        self._create_basic_pages(src_dir)

    def _create_basic_pages(self, src_dir: Path):
        """创建基础页面"""
        # Dashboard.tsx
        dashboard = '''import React, { useState, useEffect } from 'react';
import { Card, Row, Col, Statistic, Table, Tag } from 'antd';
import { useParams } from 'react-router-dom';
import axios from 'axios';

const Dashboard: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const [project, setProject] = useState<any>(null);

  useEffect(() => {
    if (id) {
      axios.get(\`/api/projects/\${id}\`).then(res => setProject(res.data));
    }
  }, [id]);

  if (!project) return <div>加载中...</div>;

  return (
    <div className="page-container">
      <h1>{project.project_name}</h1>
      <Row gutter={16}>
        <Col span={8}>
          <Card>
            <Statistic title="分析表数" value={project.tables?.length || 0} />
          </Card>
        </Col>
        <Col span={8}>
          <Card>
            <Statistic title="生成脚本" value={project.scripts?.length || 0} />
          </Card>
        </Col>
        <Col span={8}>
          <Card>
            <Statistic title="状态" value={project.status} />
          </Card>
        </Col>
      </Row>
    </div>
  );
};

export default Dashboard;
'''
        with open(src_dir / "pages" / "Dashboard.tsx", 'w') as f:
            f.write(dashboard)

        # Projects.tsx
        projects = '''import React, { useState, useEffect } from 'react';
import { Card, Table, Button, Tag, Space } from 'antd';
import { Link } from 'react-router-dom';
import axios from 'axios';

const Projects: React.FC = () => {
  const [projects, setProjects] = useState<any[]>([]);

  useEffect(() => {
    axios.get('/api/projects').then(res => setProjects(res.data));
  }, []);

  const columns = [
    { title: '项目ID', dataIndex: 'project_id', key: 'project_id' },
    { title: '项目名', dataIndex: 'project_name', key: 'project_name' },
    { title: '状态', dataIndex: 'status', key: 'status',
      render: (status: string) => (
        <Tag color={status === 'completed' ? 'green' : 'blue'}>{status}</Tag>
      )
    },
    { title: '创建时间', dataIndex: 'created_at', key: 'created_at' },
    { title: '操作', key: 'action',
      render: (_: any, record: any) => (
        <Space>
          <Link to={\`/projects/\${record.project_id}\`}>
            <Button type="link">查看</Button>
          </Link>
        </Space>
      )
    }
  ];

  return (
    <div className="page-container">
      <Card title="项目列表" extra={<Button type="primary">新建项目</Button>}>
        <Table columns={columns} dataSource={projects} rowKey="project_id" />
      </Card>
    </div>
  );
};

export default Projects;
'''
        with open(src_dir / "pages" / "Projects.tsx", 'w') as f:
            f.write(projects)

        # DataCatalog.tsx
        data_catalog = '''import React, { useState, useEffect } from 'react';
import { Card, Table, Tag, Space, Button } from 'antd';
import axios from 'axios';

const DataCatalog: React.FC = () => {
  const [tables, setTables] = useState<any[]>([]);

  useEffect(() => {
    axios.get('/api/catalog').then(res => setTables(res.data.tables || []));
  }, []);

  const columns = [
    { title: '表名', dataIndex: 'name', key: 'name' },
    { title: '数据源', dataIndex: 'source', key: 'source' },
    { title: '描述', dataIndex: 'description', key: 'description' },
    { title: '记录数', dataIndex: 'record_count', key: 'record_count' },
    { title: '字段数', dataIndex: 'fields', key: 'fields',
      render: (fields: any[]) => fields?.length || 0
    },
  ];

  return (
    <div className="page-container">
      <Card title="数据目录" extra={<Button onClick={() => window.location.reload()}>刷新</Button>}>
        <Table columns={columns} dataSource={tables} rowKey="name" expandable={{
          expandedRowRender: (record) => (
            <div style={{ padding: '8px 0' }}>
              <h4>字段详情:</h4>
              {record.fields?.map((f: any) => (
                <Tag key={f.name} style={{ margin: '4px' }}>
                  {f.name} ({f.type})
                </Tag>
              ))}
            </div>
          )
        }} />
      </Card>
    </div>
  );
};

export default DataCatalog;
'''
        with open(src_dir / "pages" / "DataCatalog.tsx", 'w') as f:
            f.write(data_catalog)

    def init_backend(self):
        """初始化后端项目"""
        backend_dir = self.web_dir / "backend"

        # main.py
        main_py = '''"""
AutoResearchDev Backend
自动生成的后端入口
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.config import get_config

from routes import projects, catalog, requirements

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

# 注册路由
app.include_router(projects.router, prefix="/api")
app.include_router(catalog.router, prefix="/api")
app.include_router(requirements.router, prefix="/api")

@app.get("/api/health")
async def health_check():
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
'''
        with open(backend_dir / "main.py", 'w') as f:
            f.write(main_py)

        # routes/__init__.py
        routes_dir = backend_dir / "routes"
        routes_dir.mkdir(parents=True, exist_ok=True)

        # projects.py
        projects_router = '''"""
项目路由
"""
from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any
import yaml

router = APIRouter(prefix="/projects", tags=["projects"])

# 模拟数据
PROJECTS = []


@router.get("")
async def get_projects() -> List[Dict[str, Any]]:
    """获取所有项目"""
    return PROJECTS


@router.get("/{project_id}")
async def get_project(project_id: str) -> Dict[str, Any]:
    """获取项目详情"""
    for p in PROJECTS:
        if p.get('project_id') == project_id:
            return p
    raise HTTPException(status_code=404, detail="Project not found")


@router.post("")
async def create_project(data: Dict[str, Any]) -> Dict[str, Any]:
    """创建项目"""
    PROJECTS.append(data)
    return {"status": "ok", "project": data}
'''
        with open(routes_dir / "projects.py", 'w') as f:
            f.write(projects_router)

        # catalog.py
        catalog_router = '''"""
数据目录路由
"""
from fastapi import APIRouter
from typing import List, Dict, Any

router = APIRouter(prefix="/catalog", tags=["catalog"])


@router.get("")
async def get_catalog() -> Dict[str, Any]:
    """获取数据目录"""
    # TODO: 从catalog.yaml读取
    return {
        "tables": [
            {
                "name": "users",
                "source": "sqlite",
                "description": "用户表",
                "record_count": 1000,
                "fields": [
                    {"name": "id", "type": "INTEGER"},
                    {"name": "name", "type": "VARCHAR(100)"}
                ]
            }
        ]
    }
'''
        with open(routes_dir / "catalog.py", 'w') as f:
            f.write(catalog_router)

        # requirements.py
        requirements_router = '''"""
需求路由
"""
from fastapi import APIRouter, Body
from typing import Dict, Any

router = APIRouter(prefix="/requirements", tags=["requirements"])


@router.post("")
async def create_requirement(requirement: Dict[str, Any] = Body(...)) -> Dict[str, Any]:
    """创建需求"""
    # TODO: 调用需求处理器
    return {"status": "ok", "requirement": requirement}


@router.get("")
async def get_requirements() -> Dict[str, Any]:
    """获取需求列表"""
    return {"requirements": []}
'''
        with open(routes_dir / "requirements.py", 'w') as f:
            f.write(requirements_router)


# 全局Web生成器
_web_generator: Optional[WebGenerator] = None


def get_web_generator() -> WebGenerator:
    """获取Web生成器实例"""
    global _web_generator
    if _web_generator is None:
        _web_generator = WebGenerator()
    return _web_generator