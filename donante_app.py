"""
Portal del Donante - Sistema Cáritas
Aplicación independiente para que los donantes registren sus donaciones
"""

from flask import Flask, render_template, request, jsonify
import logging
from datetime import datetime
import os
import sys

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Crear aplicación Flask
app = Flask(__name__, 
            template_folder='app/presentation/templates',
            static_folder='app/presentation/static')

# Configuración
app.config['SECRET_KEY'] = 'donante-secret-key-2024'
app.config['JSON_AS_ASCII'] = False

# Importar repositorios
from app.infrastructure.repositories.donacion_repository import DonacionRepository
from app.infrastructure.repositories.donante_repository import DonanteRepository
from app.infrastructure.repositories.campania_repository import CampaniaRepository

# Inicializar repositorios
donacion_repo = DonacionRepository()
donante_repo = DonanteRepository()
campania_repo = CampaniaRepository()

# ==================== RUTAS DEL PORTAL ====================

@app.route('/')
def dashboard():
    """Dashboard principal del donante"""
    return render_template('donante_portal/dashboard.html', titulo='Portal del Donante')

@app.route('/mis-donaciones')
def mis_donaciones():
    """Listado de donaciones del donante"""
    return render_template('donante_portal/mis_donaciones.html', titulo='Mis Donaciones')

@app.route('/nueva-donacion')
def nueva_donacion():
    """Formulario para registrar nueva donación"""
    return render_template('donante_portal/nueva_donacion.html', titulo='Nueva Donación')

# ==================== API ENDPOINTS ====================

@app.route('/api/buscar-donante', methods=['POST'])
def api_buscar_donante():
    """API para buscar un donante por documento"""
    try:
        datos = request.get_json()
        numero_documento = datos.get('numero_documento')
        
        if not numero_documento:
            return jsonify({
                'success': False,
                'message': 'Número de documento es requerido'
            }), 400
        
        # Buscar donante existente
        donante = donante_repo.obtener_por_documento(numero_documento)
        
        if donante:
            logger.info(f"Donante encontrado: {donante['id']}")
            return jsonify({
                'success': True,
                'donante': donante
            })
        
        return jsonify({
            'success': False,
            'message': 'Donante no encontrado'
        }), 404
        
    except Exception as e:
        logger.error(f"Error buscando donante: {str(e)}")
        return jsonify({
            'success': False,
            'message': f'Error al buscar donante: {str(e)}'
        }), 500

@app.route('/api/crear-donante', methods=['POST'])
def api_crear_donante():
    """API para crear un nuevo donante"""
    try:
        datos = request.get_json()
        logger.info(f"Creando nuevo donante: {datos}")
        
        # Validar datos requeridos
        if not datos.get('nombre') or not datos.get('email'):
            return jsonify({
                'success': False,
                'message': 'Nombre y email son requeridos'
            }), 400
        
        # Crear donante
        donante_id = donante_repo.crear_donante(
            nombre=datos.get('nombre'),
            apellido=datos.get('apellido', ''),
            tipo_donante=datos.get('tipo_donante', 'Persona'),
            tipo_documento=datos.get('tipo_documento'),
            numero_documento=datos.get('numero_documento'),
            email=datos.get('email'),
            telefono=datos.get('telefono'),
            direccion=datos.get('direccion')
        )
        
        logger.info(f"Donante creado exitosamente con ID: {donante_id}")
        return jsonify({
            'success': True,
            'message': 'Donante creado exitosamente',
            'donante_id': donante_id
        })
        
    except Exception as e:
        logger.error(f"Error creando donante: {str(e)}")
        return jsonify({
            'success': False,
            'message': f'Error al crear donante: {str(e)}'
        }), 500

@app.route('/api/registrar-donacion-monetaria', methods=['POST'])
def api_registrar_monetaria():
    """API para registrar donación monetaria"""
    try:
        datos = request.get_json()
        logger.info(f"Registrando donación monetaria: {datos}")
        
        # Validar datos requeridos
        campos_requeridos = ['donante_id', 'campana_id', 'monto']
        for campo in campos_requeridos:
            if campo not in datos:
                return jsonify({
                    'success': False,
                    'message': f'Campo requerido faltante: {campo}'
                }), 400
        
        # Crear donación monetaria con nueva estructura
        donacion_id = donacion_repo.crear_donacion_monetaria(
            donante_id=int(datos.get('donante_id')),
            campana_id=int(datos.get('campana_id')),  # REQUERIDO en nuevo esquema
            monto=float(datos.get('monto')),
            metodo_pago=datos.get('metodo_pago', 'Efectivo'),
            comprobante=datos.get('numero_operacion'),
            descripcion=datos.get('observaciones'),
            usuario_registro='Portal Donante'
        )
        
        logger.info(f"Donación monetaria registrada exitosamente: ID {donacion_id}")
        return jsonify({
            'success': True,
            'message': '¡Donación monetaria registrada exitosamente!',
            'donacion_id': donacion_id
        })
        
    except Exception as e:
        logger.error(f"Error registrando donación monetaria: {str(e)}")
        return jsonify({
            'success': False,
            'message': f'Error al registrar la donación: {str(e)}'
        }), 500

@app.route('/api/registrar-donacion-especie', methods=['POST'])
def api_registrar_especie():
    """API para registrar donación en especie"""
    try:
        datos = request.get_json()
        logger.info(f"Registrando donación en especie: {datos}")
        
        # Validar datos requeridos
        campos_requeridos = ['donante_id', 'campana_id', 'almacen_id', 'tipo', 'bienes']
        for campo in campos_requeridos:
            if campo not in datos:
                return jsonify({
                    'success': False,
                    'message': f'Campo requerido faltante: {campo}'
                }), 400
        
        # Crear donación en especie con nueva estructura
        donacion_id = donacion_repo.crear_donacion_especie(
            donante_id=int(datos.get('donante_id')),
            campana_id=int(datos.get('campana_id')),  # REQUERIDO
            almacen_id=int(datos.get('almacen_id', 1)),  # Almacén por defecto: 1
            tipo=datos.get('tipo', 'Víveres'),  # Víveres, Ropa, Medicinas, etc.
            bienes=datos.get('bienes', []),  # Array de items
            descripcion=datos.get('observaciones'),
            usuario_registro='Portal Donante'
        )
        
        logger.info(f"Donación en especie registrada exitosamente: ID {donacion_id}")
        return jsonify({
            'success': True,
            'message': '¡Donación en especie registrada exitosamente!',
            'donacion_id': donacion_id
        })
        
    except Exception as e:
        logger.error(f"Error registrando donación en especie: {str(e)}")
        return jsonify({
            'success': False,
            'message': f'Error al registrar la donación: {str(e)}'
        }), 500

@app.route('/api/tipos-donacion', methods=['GET'])
def api_tipos_donacion():
    """API para obtener tipos de donación disponibles"""
    try:
        # Retornar tipos hardcoded ya que no hay tabla TiposDonacion en nuevo esquema
        tipos = {
            'monetarias': [
                {'id': 1, 'nombre': 'Efectivo', 'descripcion': 'Donación en efectivo'},
                {'id': 2, 'nombre': 'Transferencia', 'descripcion': 'Transferencia bancaria'}
            ],
            'especie': [
                {'id': 3, 'nombre': 'Víveres', 'descripcion': 'Alimentos no perecibles'},
                {'id': 4, 'nombre': 'Ropa', 'descripcion': 'Ropa y calzado'},
                {'id': 5, 'nombre': 'Medicinas', 'descripcion': 'Medicamentos y equipo médico'},
                {'id': 6, 'nombre': 'Equipos', 'descripcion': 'Equipos y tecnología'},
                {'id': 7, 'nombre': 'Otros', 'descripcion': 'Otros artículos'}
            ]
        }
        
        logger.info(f"Tipos obtenidos: {len(tipos['monetarias'])} monetarias, {len(tipos['especie'])} en especie")
        
        return jsonify({
            'success': True,
            'data': tipos
        })
        
    except Exception as e:
        logger.error(f"Error obteniendo tipos de donación: {str(e)}")
        return jsonify({
            'success': False,
            'message': f'Error al obtener tipos de donación: {str(e)}'
        }), 500

@app.route('/api/campanias-activas', methods=['GET'])
def api_campanias_activas():
    """API para obtener campañas activas"""
    try:
        # Obtener campañas activas
        campanias = campania_repo.listar_activas()
        
        logger.info(f"Obtenidas {len(campanias)} campañas activas")
        
        return jsonify({
            'success': True,
            'data': campanias
        })
        
    except Exception as e:
        logger.error(f"Error obteniendo campañas: {str(e)}")
        return jsonify({
            'success': False,
            'message': f'Error al obtener campañas: {str(e)}'
        }), 500

@app.route('/api/mis-donaciones', methods=['GET'])
def api_mis_donaciones():
    """API para obtener las donaciones del donante actual"""
    try:
        # TODO: Obtener donante_id de la sesión
        # Por ahora usamos un ID de ejemplo
        donante_id = request.args.get('donante_id', 1)
        limit = int(request.args.get('limit', 100))
        
        # Obtener donaciones del donante desde la BD
        donaciones = donacion_repo.listar_por_donante(int(donante_id))
        
        logger.info(f"Obtenidas {len(donaciones)} donaciones del donante {donante_id}")
        
        return jsonify({
            'success': True,
            'data': donaciones
        })
        
    except Exception as e:
        logger.error(f"Error obteniendo donaciones: {str(e)}")
        return jsonify({
            'success': False,
            'message': f'Error al obtener las donaciones: {str(e)}'
        }), 500

@app.route('/api/donacion/<int:donacion_id>/bienes', methods=['GET'])
def api_bienes_donacion(donacion_id):
    """API para obtener los bienes de una donación en especie"""
    try:
        from app.infrastructure.database.connection import DatabaseConnection
        db = DatabaseConnection()
        connection = db.connect()
        cursor = connection.cursor()
        
        # Obtener bienes de esta donación
        query = """
        SELECT 
            Id_bien,
            Categoria,
            Descripcion,
            Cantidad,
            UnidadMedida,
            ValorEstimado,
            FechaVencimiento,
            Estado
        FROM BIEN
        WHERE Id_donacion = ?
        ORDER BY Id_bien
        """
        
        cursor.execute(query, (donacion_id,))
        
        bienes = []
        for row in cursor.fetchall():
            bienes.append({
                'id': row.Id_bien,
                'categoria': row.Categoria or '',
                'descripcion': row.Descripcion or '',
                'cantidad': float(row.Cantidad) if row.Cantidad else 0,
                'unidad': row.UnidadMedida or 'unidades',
                'valor_estimado': float(row.ValorEstimado) if row.ValorEstimado else 0,
                'fecha_vencimiento': str(row.FechaVencimiento) if row.FechaVencimiento else None,
                'estado': row.Estado or ''
            })
        
        cursor.close()
        connection.close()
        
        logger.info(f"Obtenidos {len(bienes)} bienes para donación {donacion_id}")
        
        return jsonify({
            'success': True,
            'data': bienes
        })
        
    except Exception as e:
        logger.error(f"Error obteniendo bienes de donación {donacion_id}: {str(e)}")
        return jsonify({
            'success': False,
            'message': f'Error al obtener bienes: {str(e)}'
        }), 500

@app.route('/api/estadisticas-donante', methods=['GET'])
def api_estadisticas_donante():
    """API para obtener estadísticas del donante"""
    try:
        donante_id = request.args.get('donante_id', 1)
        
        # Obtener estadísticas básicas
        donaciones = donacion_repo.listar_por_donante(int(donante_id))
        
        total_donaciones = len(donaciones)
        monto_total = sum([d.get('Monto', 0) for d in donaciones if d.get('Tipo') == 'Efectivo'])
        
        estadisticas = {
            'total_donaciones': total_donaciones,
            'monto_total': monto_total,
            'donaciones_efectivo': len([d for d in donaciones if d.get('Tipo') == 'Efectivo']),
            'donaciones_especie': len([d for d in donaciones if d.get('Tipo') != 'Efectivo'])
        }
        
        logger.info(f"Estadísticas obtenidas para donante {donante_id}: {estadisticas}")
        
        return jsonify({
            'success': True,
            'data': estadisticas
        })
        
    except Exception as e:
        logger.error(f"Error obteniendo estadísticas: {str(e)}")
        return jsonify({
            'success': False,
            'message': f'Error al obtener estadísticas: {str(e)}'
        }), 500

@app.route('/api/estadisticas-generales', methods=['GET'])
def api_estadisticas_generales():
    """API para obtener estadísticas generales del sistema"""
    try:
        # Obtener estadísticas generales
        estadisticas = donacion_repo.obtener_estadisticas_generales()
        
        logger.info(f"Estadísticas generales obtenidas")
        
        return jsonify({
            'success': True,
            'data': estadisticas
        })
        
    except Exception as e:
        logger.error(f"Error obteniendo estadísticas generales: {str(e)}")
        return jsonify({
            'success': False,
            'message': f'Error al obtener estadísticas generales: {str(e)}'
        }), 500

# ==================== MANEJADORES DE ERRORES ====================

@app.errorhandler(404)
def not_found(error):
    """Página no encontrada"""
    return jsonify({
        'success': False,
        'message': 'Página no encontrada'
    }), 404

@app.errorhandler(500)
def internal_error(error):
    """Error interno del servidor"""
    logger.error(f"Error 500: {str(error)}")
    return jsonify({
        'success': False,
        'message': 'Error interno del servidor'
    }), 500

# ==================== FUNCIÓN PRINCIPAL ====================

if __name__ == '__main__':
    try:
        logger.info("=" * 60)
        logger.info("Iniciando Portal del Donante - Sistema Cáritas")
        logger.info("=" * 60)
        
        print("\n")
        print("╔" + "═" * 58 + "╗")
        print("║" + " " * 58 + "║")
        print("║" + "     ❤️  PORTAL DEL DONANTE - Sistema Cáritas".center(58) + "║")
        print("║" + " " * 58 + "║")
        print("║" + "     Versión: 1.0".ljust(58) + "║")
        print("║" + "     Puerto: 5001".ljust(58) + "║")
        print("║" + " " * 58 + "║")
        print("║" + "     🌐 Dashboard: http://127.0.0.1:5001".ljust(58) + "║")
        print("║" + "     📝 Nueva Donación: http://127.0.0.1:5001/nueva-donacion".ljust(58) + "║")
        print("║" + "     📋 Mis Donaciones: http://127.0.0.1:5001/mis-donaciones".ljust(58) + "║")
        print("║" + " " * 58 + "║")
        print("║" + "     ✅ Sistema listo para recibir donaciones".ljust(58) + "║")
        print("║" + " " * 58 + "║")
        print("╚" + "═" * 58 + "╝")
        print("\n")
        
        # Ejecutar aplicación en puerto 5001 (diferente al admin)
        app.run(
            host='0.0.0.0',
            port=5001,
            debug=True
        )
        
    except Exception as e:
        logger.error(f"Error al iniciar la aplicación: {str(e)}")
        sys.exit(1)
