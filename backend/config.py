import os


class Config:
    """配置类：所有敏感信息均从环境变量注入，仓库中不保存任何真实密钥。"""

    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-key-change-in-production'

    # ==================== MySQL 配置 ====================
    MYSQL_HOST = os.environ.get('MYSQL_HOST', 'localhost')
    MYSQL_PORT = int(os.environ.get('MYSQL_PORT', 3306))
    MYSQL_USER = os.environ.get('MYSQL_USER', 'root')
    MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD', '')
    MYSQL_DB = os.environ.get('MYSQL_DB', 'campus_help')

    # ==================== 微信小程序配置 ====================
    WX_APPID = os.environ.get('WX_APPID', '')
    WX_SECRET = os.environ.get('WX_SECRET', '')

    SESSION_COOKIE_SAMESITE = 'None'
    SESSION_COOKIE_SECURE = False  # 开发环境使用 HTTP

    # ==================== DeepSeek AI 配置 ====================
    DEEPSEEK_API_KEY = os.environ.get('DEEPSEEK_API_KEY', '')
    DEEPSEEK_BASE_URL = os.environ.get('DEEPSEEK_BASE_URL', 'https://api.deepseek.com/v1')
