"""
Controlador de Entregas - CAPA DE PRESENTACIÓN
"""
from flask import Blueprint, render_template, request, jsonify, flash, redirect, url_for
from app.infrastructure.repositories.entrega_repository import EntregaRepository
import logging

logger = logging.getLogger(__name__)

# Crear Blueprint
entrega_bp = Blueprint('entregas', __name__)
entrega_repo = EntregaRepository()


@entrega_bp.route('/')
def index():
    """Lista todas las entregas"""
    try:
        entregas = entrega_repo.listar_todas()
        
        return render_template(
            'entregas/index.html',
            entregas=entregas,
            titulo='Gestión de Entregas'
        )
    except Exception as e:
        logger.error(f"Error listando entregas: {e}")
        flash(f'Error al cargar entregas: {str(e)}', 'error')
        return render_template('entregas/index.html', entregas=[])


@entrega_bp.route('/<int:entrega_id>')
def detalle(entrega_id):
    """Muestra el detalle de una entrega"""
    try:
        entrega = entrega_repo.obtener_por_id(entrega_id)
        if not entrega:
            flash('Entrega no encontrada', 'warning')
            return redirect(url_for('entregas.index'))
        
        detalles = entrega_repo.obtener_detalles_entrega(entrega_id)
        
        return render_template(
            'entregas/detalle.html',
            entrega=entrega,
            detalles=detalles,
            titulo=f'Entrega #{entrega_id}'
        )
    except Exception as e:
        logger.error(f"Error obteniendo entrega {entrega_id}: {e}")
        flash(f'Error al cargar entrega: {str(e)}', 'error')
        return redirect(url_for('entregas.index'))


@entrega_bp.route('/nueva', methods=['GET', 'POST'])
def nueva_entrega():
    """Formulario unificado para crear distribución completa"""
    print("=" * 80)
    print("🔥 CONTROLLER nueva_entrega() EJECUTÁNDOSE")
    print(f"🔥 Método HTTP: {request.method}")
    print("=" * 80)
    
    if request.method == 'GET':
        print("📋 Cargando datos para formulario GET...")
        # Mostrar formulario
        from app.infrastructure.repositories.beneficiario_repository import BeneficiarioRepository
        from app.infrastructure.repositories.campania_repository import CampaniaRepository
        from app.infrastructure.database.connection import DatabaseConnection
        
        beneficiario_repo = BeneficiarioRepository()
        campania_repo = CampaniaRepository()
        db = DatabaseConnection()
        
        # Obtener bienes disponibles
        bienes = []
        try:
            query_bienes = """
            SELECT 
                b.Id_bien,
                b.Nombre,
                b.Categoria,
                b.Cantidad,
                b.UnidadMedida,
                d.Tipo as TipoDonacion
            FROM BIEN b
            INNER JOIN DONACION d ON b.Id_donacion = d.Id_donacion
            WHERE b.Cantidad > 0 AND b.Estado = 'Disponible'
            ORDER BY b.Nombre
            """
            
            results = db.execute_query(query_bienes)
            for row in results:
                bienes.append({
                    'Id_bien': row.get('Id_bien'),
                    'Descripcion': row.get('Nombre', ''),
                    'Categoria': row.get('Categoria', ''),
                    'CantidadDisponible': row.get('Cantidad', 0),
                    'Unidad': row.get('UnidadMedida', ''),
                    'TipoDonacion': row.get('TipoDonacion', '')
                })
            logger.info(f"OK Se cargaron {len(bienes)} bienes disponibles")
            
        except Exception as e:
            logger.error(f"X Error cargando bienes: {e}")
            flash('No se pudieron cargar los bienes disponibles', 'warning')
            bienes = []
        
        # Obtener beneficiarios
        beneficiarios = []
        try:
            beneficiarios = beneficiario_repo.listar_todos(limite=200)
            logger.info(f"OK Se cargaron {len(beneficiarios)} beneficiarios")
        except Exception as e:
            logger.error(f"X Error cargando beneficiarios: {e}")
            flash('No se pudieron cargar los beneficiarios', 'warning')
            beneficiarios = []
        
        # Obtener campañas
        campanias = []
        try:
            campanias_raw = campania_repo.listar_todas()
            # Normalizar los nombres de campos
            for camp in campanias_raw:
                campanias.append({
                    'id': camp.get('Id_campania'),
                    'nombre': camp.get('Nombre', ''),
                    'tipo': camp.get('Tipo', ''),
                    'estado': camp.get('Estado', ''),
                    'fecha_inicio': camp.get('FechaInicio'),
                    'fecha_fin': camp.get('FechaFin')
                })
            logger.info(f"OK Se cargaron {len(campanias)} campañas")
        except Exception as e:
            logger.error(f"X Error cargando campañas: {e}")
            flash('No se pudieron cargar las campañas', 'warning')
            campanias = []
        
        # Log de resumen
        logger.info(f"=== FORMULARIO NUEVA ENTREGA ===")
        logger.info(f"Bienes: {len(bienes)}, Beneficiarios: {len(beneficiarios)}, Campañas: {len(campanias)}")
        
        # DEBUG: Mostrar primeros elementos
        if bienes:
            logger.info(f"Primer bien: {bienes[0]}")
        if beneficiarios:
            logger.info(f"Primer beneficiario: {beneficiarios[0]}")
        if campanias:
            logger.info(f"Primera campaña: {campanias[0]}")
        
        return render_template(
            'entregas/nueva.html',
            bienes=bienes,
            beneficiarios=beneficiarios,
            campanias=campanias,
            titulo='Registrar Nueva Entrega'
        )
    
    else:
        # Procesar creación de distribución
        try:
            beneficiario_id = request.form.get('beneficiario_id', type=int)
            campana_id = request.form.get('campana_id', type=int)
            tipo_entrega = request.form.get('tipo_entrega', 'Fisica')  # Fisica o Monetaria
            fecha = request.form.get('fecha')
            responsable = request.form.get('responsable', 'Admin Web')
            lugar_entrega = request.form.get('lugar_entrega', '')
            estado = request.form.get('estado', 'Completada')
            observaciones = request.form.get('observaciones', '')
            
            logger.info(f"Procesando entrega tipo: {tipo_entrega}")
            
            if not beneficiario_id:
                flash('Debe seleccionar un beneficiario', 'error')
                return redirect(url_for('entregas.nueva_entrega'))
            
            if not campana_id:
                flash('Debe seleccionar una campaña', 'error')
                return redirect(url_for('entregas.nueva_entrega'))
            
            # Procesar según tipo de entrega
            if tipo_entrega == 'Monetaria':
                # ENTREGA MONETARIA
                monto_monetario = request.form.get('monto_monetario', type=float)
                concepto_monetario = request.form.get('concepto_monetario', '')
                
                if not monto_monetario or monto_monetario <= 0:
                    flash('Debe ingresar un monto válido mayor a 0', 'error')
                    return redirect(url_for('entregas.nueva_entrega'))
                
                if not concepto_monetario:
                    flash('Debe ingresar un concepto para la entrega monetaria', 'error')
                    return redirect(url_for('entregas.nueva_entrega'))
                
                logger.info(f"Registrando entrega monetaria: ${monto_monetario} - {concepto_monetario}")
                
                # Crear distribución monetaria
                distribucion_id = entrega_repo.crear_entrega_monetaria(
                    beneficiario_id=beneficiario_id,
                    campana_id=campana_id,
                    monto=monto_monetario,
                    concepto=concepto_monetario,
                    responsable=responsable,
                    lugar_entrega=lugar_entrega,
                    observaciones=observaciones
                )
                
                flash(f'Entrega monetaria registrada exitosamente. ID: #{distribucion_id}', 'success')
                return redirect(url_for('entregas.detalle', entrega_id=distribucion_id))
                
            else:
                # ENTREGA FÍSICA (BIENES)
                bienes = []
                bien_ids = request.form.getlist('bien_id[]')
                cantidades = request.form.getlist('cantidad[]')
                
                for bien_id, cantidad in zip(bien_ids, cantidades):
                    if bien_id and cantidad:
                        bienes.append({
                            'bien_id': int(bien_id),
                            'cantidad': float(cantidad)
                        })
                
                if not bienes:
                    flash('Debe seleccionar al menos un bien para entregar', 'error')
                    return redirect(url_for('entregas.nueva_entrega'))
                
                logger.info(f"Registrando entrega física: {len(bienes)} bienes")
                
                # Crear la distribución física
                distribucion_id = entrega_repo.crear_entrega(
                    beneficiario_id=beneficiario_id,
                    campana_id=campana_id,
                    fecha=fecha if fecha else None,
                    responsable=responsable,
                    lugar_entrega=lugar_entrega,
                    estado=estado,
                    observaciones=observaciones,
                    bienes=bienes
                )
                
                flash(f'Distribución registrada exitosamente. ID: #{distribucion_id}', 'success')
                return redirect(url_for('entregas.detalle', entrega_id=distribucion_id))
            
        except Exception as e:
            logger.error(f"Error creando distribución: {e}")
            flash(f'Error al crear distribución: {str(e)}', 'error')
            return redirect(url_for('entregas.nueva_entrega'))
