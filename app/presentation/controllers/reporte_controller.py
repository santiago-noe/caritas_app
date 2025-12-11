"""
Controlador de Reportes - CAPA DE PRESENTACIÓN
"""
from flask import Blueprint, render_template, request, jsonify, send_file, flash
from app.infrastructure.repositories.donacion_repository import DonacionRepository
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

# Crear Blueprint
reporte_bp = Blueprint('reportes', __name__)
donacion_repo = DonacionRepository()


@reporte_bp.route('/')
def index():
    """Página principal de reportes"""
    try:
        from app.infrastructure.repositories.campania_repository import CampaniaRepository
        campania_repo = CampaniaRepository()
        
        # Obtener todas las campañas para el selector
        campanias = campania_repo.listar_todas()
        
        return render_template('reportes/index.html', titulo='Reportes', campanias=campanias)
    except Exception as e:
        logger.error(f"Error cargando reportes: {e}")
        return render_template('reportes/index.html', titulo='Reportes', campanias=[])


@reporte_bp.route('/campana/<int:campana_id>')
def por_campana(campana_id):
    """Genera reporte detallado por campaña"""
    try:
        from app.infrastructure.repositories.campania_repository import CampaniaRepository
        
        campania_repo = CampaniaRepository()
        donacion_repo = DonacionRepository()
        
        # Obtener información de la campaña
        campana = campania_repo.obtener_por_id(campana_id)
        
        if not campana:
            flash(f'No se encontró la campaña #{campana_id}', 'warning')
            return redirect(url_for('reportes.index'))
        
        # Obtener estadísticas de la campaña usando las funciones de la BD
        estadisticas = campania_repo.obtener_estadisticas(campana_id)
        
        # Obtener lista completa de donaciones de la campaña
        donaciones = donacion_repo.listar_donaciones_por_campana(campana_id)
        
        datos = {
            'campana': campana,
            'estadisticas': estadisticas,
            'donaciones': donaciones
        }
        
        return render_template(
            'reportes/campana.html',
            datos=datos,
            titulo=f'Reporte: {campana.get("nombre", "Campaña")}'
        )
    except Exception as e:
        logger.error(f"Error generando reporte de campaña {campana_id}: {e}")
        flash(f'Error al generar reporte: {str(e)}', 'error')
        return render_template('reportes/campana.html', datos={})


@reporte_bp.route('/periodo', methods=['GET'])
def por_periodo():
    """Genera reporte por período - Muestra DONACIONES y ENTREGAS"""
    try:
        # Obtener fechas del request o usar defaults (año 2024 para datos históricos)
        fecha_inicio = request.args.get('fecha_inicio', '2024-12-01')
        fecha_fin = request.args.get('fecha_fin', '2024-12-31')
        
        from app.infrastructure.database.connection import db
        
        # ============== CONSULTAR DONACIONES ==============
        query_donaciones = """
        SELECT 
            d.Id_donacion,
            d.Fecha,
            d.Tipo,
            d.Monto,
            d.Descripcion,
            d.Estado,
            don.Nombre as DonantNombre,
            c.Nombre as CampaniaNombre
        FROM DONACION d
        LEFT JOIN DONANTE don ON d.Id_donante = don.Id_donante
        LEFT JOIN CAMPANIA c ON d.Id_campania = c.Id_campania
        WHERE d.Fecha BETWEEN ? AND ?
        ORDER BY d.Fecha DESC
        """
        
        donaciones_results = db.execute_query(query_donaciones, (fecha_inicio, fecha_fin))
        
        # Calcular totales de donaciones
        total_donaciones = len(donaciones_results)
        monto_total_donaciones = sum([float(r.get('Monto', 0) or 0) for r in donaciones_results if r.get('Tipo') == 'Efectivo'])
        
        # Formatear donaciones para la vista
        donaciones_formateadas = []
        for row in donaciones_results:
            donaciones_formateadas.append({
                'id': row['Id_donacion'],
                'fecha': row['Fecha'].strftime('%d/%m/%Y') if row['Fecha'] else 'N/A',
                'tipo': row['Tipo'] or 'N/A',
                'donante': row['DonantNombre'] or 'Anónimo',
                'campana': row['CampaniaNombre'] or 'Sin campaña',
                'monto_cantidad': f"S/ {row['Monto']:.2f}" if row['Tipo'] == 'Efectivo' and row['Monto'] else 'En especie',
                'estado': 'Activo' if row['Estado'] == 1 else 'Inactivo'
            })
        
        # ============== CONSULTAR ENTREGAS ==============
        query_entregas = """
        SELECT 
            dis.Id_distribucion,
            dis.Fecha,
            dis.TipoEntrega,
            dis.MontoMonetario,
            dis.ConceptoMonetario,
            dis.Estado,
            ben.NombreCompleto as BeneficiarioNombre,
            ben.DniRuc as BeneficiarioDNI,
            c.Nombre as CampaniaNombre
        FROM DISTRIBUCION dis
        INNER JOIN BENEFICIARIO ben ON dis.Id_beneficiario = ben.Id_beneficiario
        LEFT JOIN CAMPANIA c ON dis.Id_campania = c.Id_campania
        WHERE dis.Fecha BETWEEN ? AND ?
        ORDER BY dis.Fecha DESC
        """
        
        entregas_results = db.execute_query(query_entregas, (fecha_inicio, fecha_fin))
        
        # Calcular totales de entregas
        total_entregas = len(entregas_results)
        monto_total_entregas = sum([float(r.get('MontoMonetario', 0) or 0) for r in entregas_results if r.get('TipoEntrega') == 'Monetaria'])
        
        # Formatear entregas para la vista
        entregas_formateadas = []
        for row in entregas_results:
            entregas_formateadas.append({
                'id': row['Id_distribucion'],
                'fecha': row['Fecha'].strftime('%d/%m/%Y') if row['Fecha'] else 'N/A',
                'tipo': row['TipoEntrega'] or 'Física',
                'beneficiario': f"{row['BeneficiarioNombre']} (DNI: {row['BeneficiarioDNI']})" if row['BeneficiarioNombre'] else 'N/A',
                'campana': row['CampaniaNombre'] or 'Sin campaña',
                'monto_concepto': f"S/ {row['MontoMonetario']:.2f}" if row['TipoEntrega'] == 'Monetaria' and row['MontoMonetario'] else row['ConceptoMonetario'] or 'Bienes físicos',
                'estado': row['Estado'] or 'Completada'
            })
        
        datos = {
            'fecha_inicio': datetime.strptime(fecha_inicio, '%Y-%m-%d').strftime('%d/%m/%Y'),
            'fecha_fin': datetime.strptime(fecha_fin, '%Y-%m-%d').strftime('%d/%m/%Y'),
            'donaciones': donaciones_formateadas,
            'total_donaciones': total_donaciones,
            'monto_total_donaciones': monto_total_donaciones,
            'entregas': entregas_formateadas,
            'total_entregas': total_entregas,
            'monto_total_entregas': monto_total_entregas
        }
        
        return render_template(
            'reportes/periodo.html',
            datos=datos,
            titulo='Reporte por Período'
        )
    except Exception as e:
        logger.error(f"Error generando reporte por período: {e}")
        flash(f'Error al generar reporte: {str(e)}', 'error')
        return render_template('reportes/periodo.html', datos={
            'fecha_inicio': fecha_inicio,
            'fecha_fin': fecha_fin,
            'donaciones': [],
            'total_donaciones': 0,
            'monto_total_donaciones': 0,
            'entregas': [],
            'total_entregas': 0,
            'monto_total_entregas': 0
        })


@reporte_bp.route('/transparencia')
def transparencia():
    """Reporte de transparencia de donaciones"""
    try:
        from app.infrastructure.repositories.donacion_repository_new import DonacionRepository
        donacion_repo_new = DonacionRepository()
        
        # Obtener todas las donaciones para transparencia
        donaciones = donacion_repo_new.listar_todas(limite=1000)
        
        return render_template(
            'reportes/transparencia.html',
            titulo='Reporte de Transparencia',
            donaciones=donaciones
        )
    except Exception as e:
        logger.error(f"Error generando reporte de transparencia: {e}")
        return render_template(
            'reportes/transparencia.html',
            titulo='Reporte de Transparencia',
            donaciones=[]
        )
        flash(f'Error al generar reporte: {str(e)}', 'error')
        return render_template('reportes/transparencia.html', donaciones=[])


@reporte_bp.route('/api/estadisticas')
def api_estadisticas():
    """API para obtener estadísticas generales"""
    try:
        estadisticas = donacion_repo.obtener_estadisticas_generales()
        
        return jsonify({
            'success': True,
            'data': estadisticas
        })
    except Exception as e:
        logger.error(f"Error obteniendo estadísticas: {e}")
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500
