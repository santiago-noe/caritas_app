"""
Controlador del Portal de Donantes - CAPA DE PRESENTACIÓN
Dashboard y funcionalidades para que los donantes registren sus donaciones
"""
from flask import Blueprint, render_template, request, jsonify, flash, redirect, url_for
from app.infrastructure.repositories.donacion_repository import DonacionRepository
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

# Crear Blueprint
donante_portal_bp = Blueprint('donante_portal', __name__, url_prefix='/donante')
donacion_repo = DonacionRepository()


@donante_portal_bp.route('/')
def dashboard():
    """Dashboard principal para donantes"""
    return render_template('donante_portal/dashboard.html', titulo='Portal del Donante')


@donante_portal_bp.route('/mis-donaciones')
def mis_donaciones():
    """Listado de donaciones del donante actual"""
    # TODO: Implementar autenticación y filtrar por donante_id de sesión
    return render_template('donante_portal/mis_donaciones.html', titulo='Mis Donaciones')


@donante_portal_bp.route('/nueva-donacion')
def nueva_donacion():
    """Formulario para registrar nueva donación"""
    return render_template('donante_portal/nueva_donacion.html', titulo='Nueva Donación')


@donante_portal_bp.route('/api/registrar-donacion-monetaria', methods=['POST'])
def api_registrar_monetaria():
    """API para registrar donación monetaria"""
    try:
        datos = request.get_json()
        
        # Validar datos requeridos
        if not datos.get('donante_id') or not datos.get('tipo_donacion_id') or not datos.get('monto_efectivo'):
            return jsonify({
                'success': False,
                'message': 'Faltan datos requeridos'
            }), 400
        
        # Registrar donación
        donacion_id = donacion_repo.crear_donacion_monetaria(
            donante_id=int(datos.get('donante_id')),
            tipo_donacion_id=int(datos.get('tipo_donacion_id')),
            monto_efectivo=float(datos.get('monto_efectivo')),
            moneda=datos.get('moneda', 'PEN'),
            metodo_recepcion=datos.get('metodo_recepcion'),
            id_transaccion=datos.get('id_transaccion'),
            campana_id=int(datos.get('campana_id')) if datos.get('campana_id') else None,
            numero_recibo=datos.get('numero_recibo'),
            observaciones=datos.get('observaciones'),
            usuario_registro=datos.get('usuario_registro', 'Sistema')
        )
        
        logger.info(f"Donación monetaria registrada con ID: {donacion_id}")
        
        return jsonify({
            'success': True,
            'message': 'Donación registrada exitosamente',
            'donacion_id': donacion_id
        })
        
    except Exception as e:
        logger.error(f"Error registrando donación monetaria: {e}")
        return jsonify({
            'success': False,
            'message': f'Error al registrar donación: {str(e)}'
        }), 500


@donante_portal_bp.route('/api/registrar-donacion-especie', methods=['POST'])
def api_registrar_especie():
    """API para registrar donación en especie"""
    try:
        datos = request.get_json()
        
        # Validar datos requeridos
        if not datos.get('donante_id') or not datos.get('tipo_donacion_id') or not datos.get('cantidad'):
            return jsonify({
                'success': False,
                'message': 'Faltan datos requeridos'
            }), 400
        
        # Registrar donación
        donacion_id = donacion_repo.crear_donacion_especie(
            donante_id=int(datos.get('donante_id')),
            tipo_donacion_id=int(datos.get('tipo_donacion_id')),
            cantidad=float(datos.get('cantidad')),
            unidad_medida=datos.get('unidad_medida', 'unidades'),
            descripcion_detalle=datos.get('descripcion_detalle', ''),
            fecha_vencimiento=datos.get('fecha_vencimiento'),
            id_envio_encomienda=int(datos.get('id_envio_encomienda')) if datos.get('id_envio_encomienda') else None,
            campana_id=int(datos.get('campana_id')) if datos.get('campana_id') else None,
            numero_recibo=datos.get('numero_recibo'),
            observaciones=datos.get('observaciones'),
            usuario_registro=datos.get('usuario_registro', 'Sistema')
        )
        
        logger.info(f"Donación en especie registrada con ID: {donacion_id}")
        
        return jsonify({
            'success': True,
            'message': 'Donación registrada exitosamente',
            'donacion_id': donacion_id
        })
        
    except Exception as e:
        logger.error(f"Error registrando donación en especie: {e}")
        return jsonify({
            'success': False,
            'message': f'Error al registrar donación: {str(e)}'
        }), 500


@donante_portal_bp.route('/api/tipos-donacion')
def api_tipos_donacion():
    """API para obtener tipos de donación disponibles"""
    try:
        # TODO: Crear método en repositorio para obtener tipos de donación
        # Por ahora retornar tipos básicos
        tipos = [
            {'id': 1, 'nombre': 'Efectivo PEN', 'categoria': 'Monetaria'},
            {'id': 2, 'nombre': 'Efectivo USD', 'categoria': 'Monetaria'},
            {'id': 3, 'nombre': 'Alimentos No Perecibles', 'categoria': 'En Especie'},
            {'id': 4, 'nombre': 'Alimentos Perecibles', 'categoria': 'En Especie'},
            {'id': 5, 'nombre': 'Ropa Nueva', 'categoria': 'En Especie'},
            {'id': 6, 'nombre': 'Ropa Usada', 'categoria': 'En Especie'},
            {'id': 7, 'nombre': 'Medicinas', 'categoria': 'En Especie'},
            {'id': 8, 'nombre': 'Productos de Limpieza', 'categoria': 'En Especie'}
        ]
        
        return jsonify({
            'success': True,
            'data': tipos
        })
        
    except Exception as e:
        logger.error(f"Error obteniendo tipos de donación: {e}")
        return jsonify({
            'success': False,
            'message': f'Error: {str(e)}'
        }), 500
