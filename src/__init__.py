"""
AutoResearchDev - 自我迭代的研究开发系统
"""

from .config import get_config, Config
from .db_manager import get_db_manager, DatabaseManager
from .data_explorer import get_data_explorer, DataExplorer
from .requirement_handler import get_requirement_handler, RequirementHandler
from .analyzer import get_analyzer, Analyzer
from .code_generator import get_code_generator, CodeGenerator
from .web_generator import get_web_generator, WebGenerator

__version__ = "1.0.0"

__all__ = [
    "get_config",
    "Config",
    "get_db_manager",
    "DatabaseManager",
    "get_data_explorer",
    "DataExplorer",
    "get_requirement_handler",
    "RequirementHandler",
    "get_analyzer",
    "Analyzer",
    "get_code_generator",
    "CodeGenerator",
    "get_web_generator",
    "WebGenerator",
]