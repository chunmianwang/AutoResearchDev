"""
Configuration Loader Module
加载项目配置和数据库配置
"""

import os
from pathlib import Path
from typing import Any, Dict, Optional

import yaml
from pydantic import BaseModel
from pydantic_settings import BaseSettings


class ProjectConfig(BaseModel):
    """项目配置"""
    name: str = "AutoResearchDev"
    version: str = "1.0.0"
    description: str = ""
    scope: Dict[str, Any] = {}
    research: Dict[str, Any] = {}
    data: Dict[str, Any] = {}
    logging: Dict[str, Any] = {}


class DatabaseConfig(BaseSettings):
    """数据库配置"""
    sql_database: Dict[str, Any] = {}
    mongodb: Dict[str, Any] = {}
    elasticsearch: Dict[str, Any] = {}


class Config:
    """配置管理类"""

    def __init__(self, base_path: Optional[Path] = None):
        if base_path is None:
            base_path = Path(__file__).parent.parent
        self.base_path = base_path
        self._project_config: Optional[ProjectConfig] = None
        self._database_config: Optional[DatabaseConfig] = None

    @property
    def project_config(self) -> ProjectConfig:
        """获取项目配置"""
        if self._project_config is None:
            self._load_project_config()
        return self._project_config

    @property
    def database_config(self) -> DatabaseConfig:
        """获取数据库配置"""
        if self._database_config is None:
            self._load_database_config()
        return self._database_config

    def _load_project_config(self):
        """加载项目配置"""
        config_file = self.base_path / "config" / "project.yaml"
        if config_file.exists():
            with open(config_file, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f)
                self._project_config = ProjectConfig(**data)
        else:
            self._project_config = ProjectConfig()

    def _load_database_config(self):
        """加载数据库配置"""
        config_file = self.base_path / "config" / "database.yaml"
        if config_file.exists():
            with open(config_file, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f)
                self._database_config = DatabaseConfig(**data)
        else:
            self._database_config = DatabaseConfig()

    def get_research_dir(self, project_id: str = "") -> Path:
        """获取研究目录"""
        if project_id:
            return self.base_path / "research" / project_id
        return self.base_path / "research"

    def get_data_dir(self, subdir: str = "raw", project_id: str = "") -> Path:
        """获取数据目录"""
        if project_id:
            return self.base_path / "data" / subdir / project_id
        return self.base_path / "data" / subdir

    def get_metadata_dir(self) -> Path:
        """获取元数据目录"""
        return self.base_path / "data" / "metadata"

    def get_catalog_file(self) -> Path:
        """获取总表文件"""
        return self.base_path / "data" / "metadata" / "catalog.yaml"

    def get_tables_dir(self) -> Path:
        """获取表描述目录"""
        return self.base_path / "data" / "metadata" / "tables"


# 全局配置实例
config = Config()


def get_config() -> Config:
    """获取配置实例"""
    return config