"""
Controlador de Donaciones - CAPA DE PRESENTACIÓN
Maneja las peticiones HTTP relacionadas con donaciones
"""
from flask import Blueprint, render_template, request, jsonify, flash, redirect, url_for
import logging
from datetime import datetime

from app.application.use_cases.registrar_donacion_monetaria import RegistrarDonacionMonetariaUseCase
from app.application.use_cases.registrar_donacion_especie import RegistrarDonacionEspecieUseCase
from app.application.use_cases.listar_donaciones import ListarDonacionesUseCase

logger = logging.getLogger(__name__)

# Crear Blueprint
donacion_bp = Blueprint('donaciones', __name__)


@donacion_bp.route('/')
def index():
    """Lista todas las donaciones"""
    try:
        use_case = ListarDonacionesUseCase()
        donaciones = use_case.ejecutar(limite=50)
        
        return render_template(
            'donaciones/index.html',
            donaciones=donaciones,
            titulo='Gestión de Donaciones'
        )
    except Exception as e:
        logger.error(f"Error listando donaciones: {e}")
        flash(f'Error al cargar donaciones: {str(e)}', 'error')
        return render_template('donaciones/index.html', donaciones=[])


@donacion_bp.route('/nueva', methods=['GET'])
def nueva():
    """Formulario para registrar nueva donación"""
    return render_template('donaciones/nueva.html', titulo='Nueva Donación')


@donacion_bp.route('/monetaria', methods=['POST'])
def crear_monetaria():
    """Registra una nueva donación monetaria"""
    try:
        # Obtener datos del formulario
        data = request.form if request.form else request.json
        
        # Validar datos requeridos
        if not data.get('donante_id') or not data.get('monto_efectivo'):
            return jsonify({
                'success': False,
                'message': 'Datos incompletos'
            }), 400
        
        # Ejecutar caso de uso
        use_case = RegistrarDonacionMonetariaUseCase()
        donacion_id = use_case.ejecutar(
            donante_id=int(data.get('donante_id')),
            tipo_donacion_id=int(data.get('tipo_donacion_id', 1)),
            monto_efectivo=float(data.get('monto_efectivo')),
            moneda=data.get('moneda', 'PEN'),
            metodo_recepcion=data.get('metodo_recepcion'),
            id_transaccion=data.get('id_transaccion'),
            url_comprobante=data.get('url_comprobante'),
            campana_id=int(data.get('campana_id')) if data.get('campana_id') else None,
            numero_recibo=data.get('numero_recibo'),
            observaciones=data.get('observaciones'),
            usuario_registro=data.get('usuario_registro', 'admin')
        )
        
        flash('Donación monetaria registrada exitosamente', 'success')
        
        return jsonify({
            'success': True,
            'message': 'Donación registrada correctamente',
            'donacion_id': donacion_id
        })
        
    except Exception as e:
        logger.error(f"Error creando donación monetaria: {e}")
        return jsonify({
            'success': False,
            'message': f'Error: {str(e)}'
        }), 500


@donacion_bp.route('/especie', methods=['POST'])
def crear_especie():
    """Registra una nueva donación en especie"""
    try:
        # Obtener datos del formulario
        data = request.form if request.form else request.json
        
        # Validar datos requeridos
        if not data.get('donante_id') or not data.get('cantidad'):
            return jsonify({
                'success': False,
                'message': 'Datos incompletos'
            }), 400
        
        # Ejecutar caso de uso
        use_case = RegistrarDonacionEspecieUseCase()
        donacion_id = use_case.ejecutar(
            donante_id=int(data.get('donante_id')),
            tipo_donacion_id=int(data.get('tipo_donacion_id', 2)),
            cantidad=float(data.get('cantidad')),
            unidad_medida=data.get('unidad_medida', 'unidades'),
            descripcion_detalle=data.get('descripcion_detalle'),
            fecha_vencimiento=datetime.strptime(data.get('fecha_vencimiento'), '%Y-%m-%d').date() if data.get('fecha_vencimiento') else None,
            id_envio_encomienda=int(data.get('id_envio_encomienda')) if data.get('id_envio_encomienda') else None,
            campana_id=int(data.get('campana_id')) if data.get('campana_id') else None,
            numero_recibo=data.get('numero_recibo'),
            observaciones=data.get('observaciones'),
            usuario_registro=data.get('usuario_registro', 'admin')
        )
        
        flash('Donación en especie registrada exitosamente', 'success')
        
        return jsonify({
            'success': True,
            'message': 'Donación registrada correctamente',
            'donacion_id': donacion_id
        })
        
    except Exception as e:
        logger.error(f"Error creando donación en especie: {e}")
        return jsonify({
            'success': False,
            'message': f'Error: {str(e)}'
        }), 500


@donacion_bp.route('/<int:donacion_id>')
def detalle(donacion_id):
    """Muestra el detalle de una donación"""
    try:
        use_case = ListarDonacionesUseCase()
        donacion = use_case.obtener_por_id(donacion_id)
        
        if not donacion:
            flash('Donación no encontrada', 'error')
            return redirect(url_for('donaciones.index'))
        
        return render_template(
            'donaciones/detalle.html',
            donacion=donacion,
            titulo=f'Donación #{donacion_id}'
        )
    except Exception as e:
        logger.error(f"Error obteniendo donación {donacion_id}: {e}")
        flash(f'Error al cargar donación: {str(e)}', 'error')
        return redirect(url_for('donaciones.index'))


@donacion_bp.route('/transparencia')
def transparencia():
    """Lista donaciones con información de transparencia"""
    try:
        use_case = ListarDonacionesUseCase()
        # Usar listar_todas con límite alto para transparencia
        donaciones = use_case.ejecutar(limite=1000)
        
        return render_template(
            'donaciones/transparencia.html',
            donaciones=donaciones,
            titulo='Transparencia de Donaciones'
        )
    except Exception as e:
        logger.error(f"Error obteniendo transparencia: {e}")
        flash(f'No se pudo cargar la información de transparencia', 'error')
        return render_template('donaciones/transparencia.html', donaciones=[], titulo='Transparencia de Donaciones')


@donacion_bp.route('/inventario')
def inventario():
    """Muestra el inventario de donaciones en especie"""
    try:
        use_case = ListarDonacionesUseCase()
        inventario = use_case.obtener_inventario()
        
        return render_template(
            'donaciones/inventario.html',
            inventario=inventario,
            titulo='Inventario Disponible'
        )
    except Exception as e:
        logger.error(f"Error obteniendo inventario: {e}")
        flash(f'Error al cargar inventario: {str(e)}', 'error')
        return render_template('donaciones/inventario.html', inventario=[])


@donacion_bp.route('/api/bienes/<int:donacion_id>', methods=['GET'])
def api_bienes_donacion(donacion_id):
    """API para obtener bienes de una donación (JSON)"""
    try:
        from app.infrastructure.repositories.donacion_repository import DonacionRepository
        repo = DonacionRepository()
        bienes = repo.obtener_bienes_donacion(donacion_id)
        
        return jsonify({
            'success': True,
            'bienes': bienes
        })
    except Exception as e:
        logger.error(f"Error obteniendo bienes de donación {donacion_id}: {e}")
        return jsonify({
            'success': False,
            'message': str(e),
            'bienes': []
        }), 500


@donacion_bp.route('/api/donaciones', methods=['GET'])
def api_listar():
    """API para listar donaciones (JSON)"""
    try:
        use_case = ListarDonacionesUseCase()
        donaciones = use_case.ejecutar(limite=100)
        
        return jsonify({
            'success': True,
            'data': donaciones
        })
    except Exception as e:
        logger.error(f"Error en API listar: {e}")
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500


@donacion_bp.route('/actualizar/<int:donacion_id>', methods=['POST'])
def actualizar_donacion(donacion_id):
    """
    Actualiza una donación existente
    ESTO ACTIVARÁ EL TRIGGER: trg_AuditarUpdateDonacion
    """
    try:
        from app.infrastructure.repositories.donacion_repository import DonacionRepository
        repo = DonacionRepository()
        
        # Obtener datos del formulario
        nuevo_monto = request.form.get('monto')
        nuevo_estado = request.form.get('estado')
        
        if not nuevo_monto:
            flash('El monto es obligatorio', 'error')
            return redirect(url_for('donaciones.index'))
        
        # Actualizar en la base de datos (activará trigger de UPDATE)
        repo.actualizar_donacion(donacion_id, float(nuevo_monto), nuevo_estado)
        
        flash(f'Donación #{donacion_id} actualizada. Revisa la auditoría.', 'success')
        return redirect(url_for('donaciones.index'))
        
    except Exception as e:
        logger.error(f"Error actualizando donación {donacion_id}: {e}")
        flash(f'Error al actualizar: {str(e)}', 'error')
        return redirect(url_for('donaciones.index'))


@donacion_bp.route('/eliminar/<int:donacion_id>', methods=['POST'])
def eliminar_donacion(donacion_id):
    """
    Elimina (desactiva) una donación
    ESTO ACTIVARÁ EL TRIGGER: trg_AuditarDeleteDonacion
    """
    try:
        from app.infrastructure.repositories.donacion_repository import DonacionRepository
        repo = DonacionRepository()
        
        # Eliminar (cambiar estado a inactivo) - activará trigger de DELETE
        repo.eliminar_donacion(donacion_id)
        
        flash(f'Donación #{donacion_id} eliminada. Revisa la auditoría.', 'success')
        return redirect(url_for('donaciones.index'))
        
    except Exception as e:
        logger.error(f"Error eliminando donación {donacion_id}: {e}")
        flash(f'Error al eliminar: {str(e)}', 'error')
        return redirect(url_for('donaciones.index'))
