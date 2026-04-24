"""
Database Manager Module
多数据库连接管理器
"""

from typing import Any, Dict, List, Optional
from pathlib import Path

from sqlalchemy import create_engine, inspect, MetaData, Table
from sqlalchemy.engine import Engine, Result
from sqlalchemy.orm import Session, sessionmaker
from pymongo import MongoClient
from pymongo.database import Database
from elasticsearch import Elasticsearch

from ..config import get_config


class DatabaseManager:
    """多数据库管理器"""

    def __init__(self):
        self.config = get_config()
        self.db_config = self.config.database_config

        # SQL 数据库
        self.sql_engine: Optional[Engine] = None
        self.sql_session: Optional[Session] = None

        # MongoDB
        self.mongo_client: Optional[MongoClient] = None
        self.mongo_db: Optional[Database] = None

        # Elasticsearch
        self.es_client: Optional[Elasticsearch] = None

    def connect_sql(self) -> Engine:
        """连接SQL数据库"""
        if self.sql_engine is None:
            sql_cfg = self.db_config.sql_database
            db_type = sql_cfg.get('type', 'sqlite')
            database = sql_cfg.get('database', 'autoresearchdev.db')

            if db_type == 'sqlite':
                db_path = self.config.base_path / "data" / database
                db_path.parent.mkdir(parents=True, exist_ok=True)
                url = f"sqlite:///{db_path}"
            elif db_type == 'postgresql':
                url = f"postgresql://{sql_cfg.get('username', '')}:{sql_cfg.get('password', '')}@{sql_cfg.get('host', 'localhost')}:{sql_cfg.get('port', 5432)}/{sql_cfg.get('database', 'autoresearchdev')}"
            elif db_type == 'mysql':
                url = f"mysql+pymysql://{sql_cfg.get('username', '')}:{sql_cfg.get('password', '')}@{sql_cfg.get('host', 'localhost')}:{sql_cfg.get('port', 3306)}/{sql_cfg.get('database', 'autoresearchdev')}"
            else:
                raise ValueError(f"Unsupported database type: {db_type}")

            self.sql_engine = create_engine(url, echo=False)
            self.sql_session = sessionmaker(bind=self.sql_engine)()

        return self.sql_engine

    def connect_mongo(self) -> Database:
        """连接MongoDB"""
        if self.mongo_client is None:
            mongo_cfg = self.db_config.mongodb
            self.mongo_client = MongoClient(
                host=mongo_cfg.get('host', 'localhost'),
                port=mongo_cfg.get('port', 27017),
                username=mongo_cfg.get('username', ''),
                password=mongo_cfg.get('password', ''),
                authSource=mongo_cfg.get('auth_source', 'admin')
            )
            self.mongo_db = self.mongo_client[mongo_cfg.get('database', 'auto_research')]

        return self.mongo_db

    def connect_es(self) -> Elasticsearch:
        """连接Elasticsearch"""
        if self.es_client is None:
            es_cfg = self.db_config.elasticsearch
            hosts = es_cfg.get('hosts', ['http://localhost:9200'])
            self.es_client = Elasticsearch(
                hosts,
                basic_auth=(es_cfg.get('username', ''), es_cfg.get('password', '')) if es_cfg.get('username') else None
            )

        return self.sql_engine

    def get_sql_tables(self) -> List[str]:
        """获取SQL数据库所有表名"""
        engine = self.connect_sql()
        inspector = inspect(engine)
        return inspector.get_table_names()

    def get_table_columns(self, table_name: str) -> List[Dict[str, Any]]:
        """获取表结构"""
        engine = self.connect_sql()
        inspector = inspect(engine)
        columns = inspector.get_columns(table_name)
        return [
            {
                'name': col['name'],
                'type': str(col['type']),
                'nullable': col['nullable'],
                'default': str(col.get('default', ''))
            }
            for col in columns
        ]

    def execute_sql(self, query: str) -> Result:
        """执行SQL查询"""
        engine = self.connect_sql()
        return engine.execute(query)

    def get_table_count(self, table_name: str) -> int:
        """获取表记录数"""
        engine = self.connect_sql()
        result = engine.execute(f"SELECT COUNT(*) as cnt FROM {table_name}")
        return result.fetchone()[0]

    def get_table_sample(self, table_name: str, limit: int = 5) -> List[Dict]:
        """获取表样例数据"""
        engine = self.connect_sql()
        result = engine.execute(f"SELECT * FROM {table_name} LIMIT {limit}")
        columns = result.keys()
        return [dict(zip(columns, row)) for row in result.fetchall()]

    def create_table(self, table_name: str, columns: List[Dict[str, str]]):
        """创建表"""
        engine = self.connect_sql()
        metadata = MetaData()

        col_defs = []
        for col in columns:
            col_defs.append(f"{col['name']} {col['type']}")

        create_sql = f"CREATE TABLE IF NOT EXISTS {table_name} ({', '.join(col_defs)})"
        engine.execute(create_sql)

    def insert_data(self, table_name: str, data: List[Dict]):
        """插入数据"""
        if not data:
            return

        engine = self.connect_sql()
        columns = list(data[0].keys())
        placeholders = ', '.join(['?' for _ in columns])
        insert_sql = f"INSERT INTO {table_name} ({', '.join(columns)}) VALUES ({placeholders})"

        with engine.begin() as conn:
            for row in data:
                conn.execute(insert_sql, tuple(row.values()))

    def close(self):
        """关闭所有连接"""
        if self.sql_session:
            self.sql_session.close()
        if self.mongo_client:
            self.mongo_client.close()
        if self.es_client:
            self.es_client.close()


# 全局数据库管理器实例
_db_manager: Optional[DatabaseManager] = None


def get_db_manager() -> DatabaseManager:
    """获取数据库管理器实例"""
    global _db_manager
    if _db_manager is None:
        _db_manager = DatabaseManager()
    return _db_manager