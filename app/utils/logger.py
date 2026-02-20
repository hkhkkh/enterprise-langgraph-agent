import sys
from loguru import logger
from app.core.settings import get_settings

settings = get_settings()

def setup_logger():
    """
    配置全局日志记录器 (Loguru)。
    设置日志级别、格式和输出目标。
    """
    # 移除默认的 handler
    logger.remove()
    
    # 添加控制台输出
    logger.add(
        sys.stderr,
        level="DEBUG" if settings.DEBUG else "INFO",
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>"
    )
    
    # 你也可以在这里添加文件输出
    # logger.add("logs/app.log", rotation="500 MB", level="INFO")

    return logger

# 初始化并导出一个单例 logger
log = setup_logger()
