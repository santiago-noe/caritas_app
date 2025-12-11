"""
Configuración general de la aplicación
"""
import os
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()


class Config:
    """Configuración base de la aplicación"""
    
    # Flask
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    DEBUG = os.getenv('DEBUG', 'True') == 'True'
    
    # Base de Datos SQL Server
    DB_CONFIG = {
        'server': os.getenv('DB_SERVER', 'localhost'),
        'database': os.getenv('DB_NAME', 'Caritas'),
        'username': os.getenv('DB_USER', 'sa'),
        'password': os.getenv('DB_PASSWORD', 'santiago'),
        'driver': os.getenv('DB_DRIVER', 'ODBC Driver 17 for SQL Server')
    }
    
    # Aplicación
    APP_NAME = os.getenv('APP_NAME', 'Sistema Cáritas')
    APP_VERSION = os.getenv('APP_VERSION', '2.0')
    APP_HOST = os.getenv('APP_HOST', '0.0.0.0')
    APP_PORT = int(os.getenv('APP_PORT', 5000))
    
    # Archivos
    UPLOAD_FOLDER = os.getenv('UPLOAD_FOLDER', 'uploads/comprobantes')
    MAX_FILE_SIZE = int(os.getenv('MAX_FILE_SIZE', 5242880))  # 5MB
    ALLOWED_EXTENSIONS = set(os.getenv('ALLOWED_EXTENSIONS', 'jpg,jpeg,png,pdf').split(','))
    
    # Reportes
    REPORTS_FOLDER = os.getenv('REPORTS_FOLDER', 'reports')
    TEMP_FOLDER = os.getenv('TEMP_FOLDER', 'temp')
    
    # Logging
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE = os.getenv('LOG_FILE', 'logs/app.log')
    
    @staticmethod
    def init_app(app):
        """Inicializar configuración de la aplicación"""
        # Crear carpetas si no existen
        os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
        os.makedirs(Config.REPORTS_FOLDER, exist_ok=True)
        os.makedirs(Config.TEMP_FOLDER, exist_ok=True)
        os.makedirs('logs', exist_ok=True)


class DevelopmentConfig(Config):
    """Configuración para desarrollo"""
    DEBUG = True
    TESTING = False


class ProductionConfig(Config):
    """Configuración para producción"""
    DEBUG = False
    TESTING = False


class TestingConfig(Config):
    """Configuración para testing"""
    DEBUG = True
    TESTING = True
    DB_CONFIG = {
        **Config.DB_CONFIG,
        'database': 'CaritasDB_Test'
    }


# Configuraciones disponibles
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
