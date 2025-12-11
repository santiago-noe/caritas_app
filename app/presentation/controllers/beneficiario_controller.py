"""
Controlador de Beneficiarios - CAPA DE PRESENTACIÓN
"""
from flask import Blueprint, render_template, request, jsonify, flash, redirect, url_for
import logging
from app.infrastructure.repositories.beneficiario_repository import BeneficiarioRepository

logger = logging.getLogger(__name__)

# Crear Blueprint
beneficiario_bp = Blueprint('beneficiarios', __name__)

# Instanciar repositorio
beneficiario_repo = BeneficiarioRepository()


@beneficiario_bp.route('/')
def index():
    """Lista todos los beneficiarios"""
    try:
        # Obtener parámetros de búsqueda
        termino_busqueda = request.args.get('buscar', '').strip()
        estado = request.args.get('estado', '').strip()
        
        # Si hay búsqueda, usar el método buscar
        if termino_busqueda:
            beneficiarios = beneficiario_repo.buscar(termino_busqueda)
            logger.info(f"Búsqueda de '{termino_busqueda}': {len(beneficiarios)} resultados")
        else:
            beneficiarios = beneficiario_repo.listar_todos()
        
        # Filtrar por estado si se especifica
        if estado:
            if estado == 'Activo':
                beneficiarios = [b for b in beneficiarios if b.get('activo', False)]
            elif estado == 'Inactivo':
                beneficiarios = [b for b in beneficiarios if not b.get('activo', False)]
        
        return render_template(
            'beneficiarios/index.html',
            beneficiarios=beneficiarios,
            titulo='Gestión de Beneficiarios',
            termino_busqueda=termino_busqueda,
            estado_filtro=estado
        )
    except Exception as e:
        logger.error(f"Error listando beneficiarios: {e}")
        flash(f'Error al cargar beneficiarios: {str(e)}', 'error')
        return render_template('beneficiarios/index.html', beneficiarios=[])


@beneficiario_bp.route('/nuevo', methods=['GET'])
def nuevo():
    """Formulario para registrar nuevo beneficiario"""
    return render_template('beneficiarios/nuevo.html', titulo='Nuevo Beneficiario')


@beneficiario_bp.route('/crear', methods=['POST'])
def crear():
    """Registra un nuevo beneficiario"""
    try:
        # Obtener datos del formulario
        datos = {
            'tipo': request.form.get('tipo', 'Persona'),
            'nombre': request.form.get('nombre'),
            'apellido': request.form.get('apellido', ''),
            'numero_documento': request.form.get('dni') or request.form.get('numero_documento', ''),
            'fecha_nacimiento': request.form.get('fecha_nacimiento', ''),
            'genero': request.form.get('sexo', ''),
            'telefono': request.form.get('telefono', ''),
            'direccion': request.form.get('direccion', ''),
            'distrito': request.form.get('distrito', ''),
            'provincia': request.form.get('provincia', ''),
            'departamento': request.form.get('departamento', ''),
            'observaciones': request.form.get('observaciones', '')
        }
        
        logger.info(f"Creando beneficiario: {datos}")
        
        # Validar datos requeridos
        if not datos['nombre']:
            flash('El nombre es obligatorio', 'error')
            return redirect(url_for('beneficiarios.nuevo'))
        
        # Crear en la base de datos
        beneficiario_id = beneficiario_repo.crear(datos)
        
        flash(f'Beneficiario registrado exitosamente con ID: {beneficiario_id}', 'success')
        return redirect(url_for('beneficiarios.detalle', beneficiario_id=beneficiario_id))
        
    except Exception as e:
        logger.error(f"Error creando beneficiario: {e}")
        flash(f'Error al registrar beneficiario: {str(e)}', 'error')
        return redirect(url_for('beneficiarios.nuevo'))


@beneficiario_bp.route('/api/beneficiarios', methods=['POST'])
def api_crear():
    """API para crear un beneficiario"""
    try:
        datos = request.get_json()
        logger.info(f"API: Creando beneficiario: {datos}")
        
        # Validar datos requeridos
        if not datos.get('nombre'):
            return jsonify({
                'success': False,
                'error': 'El nombre es obligatorio'
            }), 400
        
        # Crear en la base de datos
        beneficiario_id = beneficiario_repo.crear(datos)
        
        beneficiario = beneficiario_repo.obtener_por_id(beneficiario_id)
        
        return jsonify({
            'success': True,
            'message': 'Beneficiario creado exitosamente',
            'data': beneficiario,
            'id': beneficiario_id
        }), 201
        
    except Exception as e:
        logger.error(f"Error en API crear: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@beneficiario_bp.route('/<int:beneficiario_id>')
def detalle(beneficiario_id):
    """Muestra el detalle de un beneficiario"""
    try:
        beneficiario = beneficiario_repo.obtener_por_id(beneficiario_id)
        
        if not beneficiario:
            flash(f'Beneficiario #{beneficiario_id} no encontrado', 'warning')
            return redirect(url_for('beneficiarios.index'))
        
        return render_template(
            'beneficiarios/detalle.html',
            beneficiario=beneficiario,
            titulo=f'Beneficiario: {beneficiario["nombre"]} {beneficiario["apellido"]}'
        )
    except Exception as e:
        logger.error(f"Error obteniendo beneficiario {beneficiario_id}: {e}")
        flash(f'Error al cargar beneficiario: {str(e)}', 'error')
        return redirect(url_for('beneficiarios.index'))


@beneficiario_bp.route('/<int:beneficiario_id>/editar', methods=['GET'])
def editar(beneficiario_id):
    """Formulario para editar un beneficiario"""
    try:
        beneficiario = beneficiario_repo.obtener_por_id(beneficiario_id)
        
        if not beneficiario:
            flash(f'Beneficiario #{beneficiario_id} no encontrado', 'warning')
            return redirect(url_for('beneficiarios.index'))
        
        return render_template(
            'beneficiarios/editar.html',
            beneficiario=beneficiario,
            titulo=f'Editar: {beneficiario["nombre"]} {beneficiario["apellido"]}'
        )
    except Exception as e:
        logger.error(f"Error cargando formulario de edición: {e}")
        flash(f'Error al cargar beneficiario: {str(e)}', 'error')
        return redirect(url_for('beneficiarios.index'))


@beneficiario_bp.route('/<int:beneficiario_id>/actualizar', methods=['POST'])
def actualizar(beneficiario_id):
    """Actualiza los datos de un beneficiario"""
    try:
        # Obtener datos del formulario
        datos = {
            'nombre': request.form.get('nombre'),
            'apellido': request.form.get('apellido'),
            'dni': request.form.get('dni'),
            'telefono': request.form.get('telefono', ''),
            'direccion': request.form.get('direccion', ''),
            'email': request.form.get('email', '')
        }
        
        logger.info(f"Actualizando beneficiario {beneficiario_id}: {datos}")
        
        # Actualizar en la base de datos
        resultado = beneficiario_repo.actualizar(beneficiario_id, datos)
        
        if resultado:
            flash(f'Beneficiario actualizado exitosamente', 'success')
        else:
            flash(f'No se pudo actualizar el beneficiario', 'warning')
        
        return redirect(url_for('beneficiarios.detalle', beneficiario_id=beneficiario_id))
        
    except Exception as e:
        logger.error(f"Error actualizando beneficiario {beneficiario_id}: {e}")
        flash(f'Error al actualizar beneficiario: {str(e)}', 'error')
        return redirect(url_for('beneficiarios.editar', beneficiario_id=beneficiario_id))


@beneficiario_bp.route('/api/beneficiarios', methods=['GET'])
def api_listar():
    """API para listar beneficiarios"""
    try:
        beneficiarios = beneficiario_repo.listar_todos()
        
        return jsonify({
            'success': True,
            'data': beneficiarios,
            'total': len(beneficiarios)
        })
    except Exception as e:
        logger.error(f"Error en API listar: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@beneficiario_bp.route('/api/beneficiarios/<int:beneficiario_id>', methods=['GET'])
def api_detalle(beneficiario_id):
    """API para obtener detalle de un beneficiario"""
    try:
        beneficiario = beneficiario_repo.obtener_por_id(beneficiario_id)
        
        if not beneficiario:
            return jsonify({
                'success': False,
                'error': 'Beneficiario no encontrado'
            }), 404
        
        return jsonify({
            'success': True,
            'data': beneficiario
        })
    except Exception as e:
        logger.error(f"Error en API detalle: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@beneficiario_bp.route('/api/beneficiarios/<int:beneficiario_id>', methods=['PUT'])
def api_actualizar(beneficiario_id):
    """API para actualizar un beneficiario"""
    try:
        datos = request.get_json()
        logger.info(f"API: Actualizando beneficiario {beneficiario_id}: {datos}")
        
        # Actualizar en la base de datos
        resultado = beneficiario_repo.actualizar(beneficiario_id, datos)
        
        if resultado:
            beneficiario = beneficiario_repo.obtener_por_id(beneficiario_id)
            return jsonify({
                'success': True,
                'message': f'Beneficiario {beneficiario_id} actualizado correctamente',
                'data': beneficiario
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Beneficiario no encontrado'
            }), 404
            
    except Exception as e:
        logger.error(f"Error en API actualizar: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@beneficiario_bp.route('/actualizar/<int:beneficiario_id>', methods=['POST'])
def actualizar_beneficiario(beneficiario_id):
    """Actualiza un beneficiario existente"""
    try:
        # Obtener datos del formulario
        datos = {
            'nombre': request.form.get('nombre'),
            'apellido': request.form.get('apellido', ''),
            'numero_documento': request.form.get('numero_documento') or request.form.get('dni', ''),
            'fecha_nacimiento': request.form.get('fecha_nacimiento', ''),
            'genero': request.form.get('genero', ''),
            'telefono': request.form.get('telefono', ''),
            'direccion': request.form.get('direccion', ''),
            'distrito': request.form.get('distrito', ''),
            'provincia': request.form.get('provincia', ''),
            'departamento': request.form.get('departamento', ''),
            'observaciones': request.form.get('observaciones', '')
        }
        
        # Actualizar en la base de datos
        beneficiario_repo.actualizar(beneficiario_id, datos)
        
        flash(f'Beneficiario #{beneficiario_id} actualizado exitosamente', 'success')
        return redirect(url_for('beneficiarios.index'))
        
    except Exception as e:
        logger.error(f"Error actualizando beneficiario {beneficiario_id}: {e}")
        flash(f'Error al actualizar: {str(e)}', 'error')
        return redirect(url_for('beneficiarios.index'))


@beneficiario_bp.route('/eliminar/<int:beneficiario_id>', methods=['POST'])
def eliminar_beneficiario(beneficiario_id):
    """Elimina (desactiva) un beneficiario"""
    try:
        # Eliminar (cambiar estado a inactivo)
        beneficiario_repo.eliminar(beneficiario_id)
        
        flash(f'Beneficiario #{beneficiario_id} eliminado exitosamente', 'success')
        return redirect(url_for('beneficiarios.index'))
        
    except Exception as e:
        logger.error(f"Error eliminando beneficiario {beneficiario_id}: {e}")
        flash(f'Error al eliminar: {str(e)}', 'error')
        return redirect(url_for('beneficiarios.index'))
