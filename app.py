"""
APLICACIÓN PRINCIPAL - Flask App
Sistema de Gestión de Donaciones - CÁRITAS
"""
from flask import Flask, render_template, jsonify, request, redirect, url_for
from flask_cors import CORS
import logging
import os
from datetime import timedelta

from config.settings import Config

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(Config.LOG_FILE),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


def create_app(config_name='default'):
    """Factory para crear la aplicación Flask"""
    
    # Crear instancia de Flask
    app = Flask(
        __name__,
        template_folder='app/presentation/templates',
        static_folder='app/presentation/static'
    )
    
    # Cargar configuración
    from config.settings import config as config_dict
    app.config.from_object(config_dict[config_name])
    Config.init_app(app)
    
    # Configurar sesiones
    app.secret_key = Config.SECRET_KEY
    app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(hours=2)
    
    # Habilitar CORS
    CORS(app)
    
    # Registrar Blueprints (controladores)
    register_blueprints(app)
    
    # Ruta principal
    @app.route('/')
    def index():
        """Dashboard principal"""
        return render_template('index.html', app_name=Config.APP_NAME)
    
    # Manejadores de errores
    @app.errorhandler(404)
    def not_found(error):
        return render_template('errors/404.html'), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        logger.error(f"Error interno: {error}")
        return render_template('errors/500.html'), 500
    
    # Health check
    @app.route('/health')
    def health_check():
        """Endpoint para verificar salud de la aplicación"""
        return jsonify({
            'status': 'healthy',
            'app': Config.APP_NAME,
            'version': Config.APP_VERSION
        })
    
    # API para verificar sincronización con portal donante
    @app.route('/api/ultimas-donaciones')
    def ultimas_donaciones():
        """Endpoint para verificar que las donaciones del portal se reflejan aquí"""
        try:
            from app.infrastructure.repositories.donacion_repository import DonacionRepository
            donacion_repo = DonacionRepository()
            
            # Obtener últimas 10 donaciones
            donaciones = donacion_repo.listar_todas(limite=10)
            
            return jsonify({
                'success': True,
                'message': 'Donaciones sincronizadas desde la base de datos',
                'total': len(donaciones),
                'data': donaciones[:10],
                'nota': 'Las donaciones registradas en el portal del donante (puerto 5001) aparecen automáticamente aquí'
            })
        except Exception as e:
            logger.error(f"Error obteniendo donaciones: {e}")
            return jsonify({
                'success': False,
                'message': f'Error: {str(e)}'
            }), 500
    
    logger.info(f"Aplicación {Config.APP_NAME} v{Config.APP_VERSION} iniciada")
    
    return app


def register_blueprints(app):
    """Registra los blueprints (controladores) de la aplicación"""
    
    # Importar controladores
    from app.presentation.controllers.donacion_controller import donacion_bp
    from app.presentation.controllers.beneficiario_controller import beneficiario_bp
    from app.presentation.controllers.entrega_controller import entrega_bp
    from app.presentation.controllers.reporte_controller import reporte_bp
    from app.presentation.controllers.donante_portal_controller import donante_portal_bp
    from app.presentation.controllers.reporte_auditoria_controller import reporte_auditoria_bp
    
    # Registrar blueprints
    app.register_blueprint(donacion_bp, url_prefix='/donaciones')
    app.register_blueprint(beneficiario_bp, url_prefix='/beneficiarios')
    app.register_blueprint(entrega_bp, url_prefix='/entregas')
    app.register_blueprint(reporte_bp, url_prefix='/reportes')
    app.register_blueprint(donante_portal_bp, url_prefix='/donante')
    app.register_blueprint(reporte_auditoria_bp, url_prefix='/reportes')
    
    logger.info("Blueprints registrados correctamente - Incluyendo Auditoría (TRIGGERS)")


# Punto de entrada
if __name__ == '__main__':
    app = create_app('development')
    
    print("\n" + "="*60)
    print(" SISTEMA CARITAS - Gestion de Donaciones")
    print("="*60)
    print(f" Version: {Config.APP_VERSION}")
    print(f" Servidor: http://127.0.0.1:5002")
    print(" Listo para registrar donaciones")
    print(" Listo para asignar beneficiarios")
    print(" Listo para generar reportes")
    print(" Auditoria disponible en: /reportes/auditoria")
    print("="*60 + "\n")
    
    app.run(
        host='0.0.0.0',
        port=5002,
        debug=Config.DEBUG
    )
