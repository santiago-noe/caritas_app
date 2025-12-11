"""
Controlador de Reportes de Auditoría
Muestra el funcionamiento de los TRIGGERS de auditoría
"""
from flask import Blueprint, render_template, jsonify, request
import logging

from app.infrastructure.database.connection import db

logger = logging.getLogger(__name__)

reporte_auditoria_bp = Blueprint('reporte_auditoria', __name__)


@reporte_auditoria_bp.route('/auditoria', methods=['GET'])
def ver_auditoria():
    """
    Vista para mostrar el log de auditoría generado por los TRIGGERS
    
    INTEGRACIÓN: Muestra datos de AUDITORIA_DONACIONES creados por:
    - trg_AuditarInsertDonacion
    - trg_AuditarUpdateDonacion
    - trg_AuditarDeleteDonacion
    """
    try:
        return render_template('reportes/auditoria.html')
    except Exception as e:
        logger.error(f"Error mostrando vista de auditoría: {e}")
        return f"Error: {e}", 500


@reporte_auditoria_bp.route('/auditoria/api/donaciones', methods=['GET'])
def obtener_auditoria_donaciones():
    """
    API: Obtiene el log de auditoría de donaciones
    
    INTEGRACIÓN: Lee tabla AUDITORIA_DONACIONES poblada por TRIGGERS
    """
    try:
        limit = request.args.get('limit', 50, type=int)
        
        query = """
        SELECT TOP (?)
            a.Id_auditoria,
            a.Id_donacion,
            a.Operacion,
            a.MontoAnterior,
            a.MontoNuevo,
            a.EstadoAnterior,
            a.EstadoNuevo,
            a.Usuario,
            a.Fecha,
            d.Tipo AS TipoDonacion,
            dn.Nombre AS NombreDonante,
            c.Nombre AS NombreCampania,
            CASE 
                WHEN a.Operacion = 'DELETE' THEN CONCAT('Donación #', a.Id_donacion, ' (Eliminada)')
                ELSE d.Tipo
            END AS TipoDonacionDisplay,
            CASE 
                WHEN a.Operacion = 'DELETE' THEN '(Registro eliminado)'
                ELSE dn.Nombre
            END AS NombreDonanteDisplay,
            CASE 
                WHEN a.Operacion = 'DELETE' THEN '(Registro eliminado)'
                ELSE c.Nombre
            END AS NombreCampaniaDisplay
        FROM AUDITORIA_DONACIONES a
        LEFT JOIN DONACION d ON a.Id_donacion = d.Id_donacion
        LEFT JOIN DONANTE dn ON d.Id_donante = dn.Id_donante
        LEFT JOIN CAMPANIA c ON d.Id_campania = c.Id_campania
        ORDER BY a.Fecha DESC, a.Id_auditoria DESC
        """
        
        # Ejecutar query (esto maneja la conexión internamente)
        results = db.execute_query(query, (limit,))
        
        # Formatear resultados
        auditoria = []
        for row in results:
            registro = {
                'id_auditoria': row['Id_auditoria'],
                'id_donacion': row['Id_donacion'],
                'operacion': row['Operacion'],
                'monto_anterior': float(row['MontoAnterior']) if row['MontoAnterior'] else None,
                'monto_nuevo': float(row['MontoNuevo']) if row['MontoNuevo'] else None,
                'estado_anterior': row['EstadoAnterior'],
                'estado_nuevo': row['EstadoNuevo'],
                'usuario': row['Usuario'],
                'fecha': row['Fecha'].isoformat() if row['Fecha'] else None,
                'tipo_donacion': row.get('TipoDonacionDisplay') or row.get('TipoDonacion') or 'N/A',
                'nombre_donante': row.get('NombreDonanteDisplay') or row.get('NombreDonante') or 'N/A',
                'nombre_campania': row.get('NombreCampaniaDisplay') or row.get('NombreCampania') or 'N/A'
            }
            auditoria.append(registro)
        
        return jsonify({
            'success': True,
            'total': len(auditoria),
            'data': auditoria
        })
        
    except Exception as e:
        logger.error(f"Error obteniendo auditoría de donaciones: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@reporte_auditoria_bp.route('/auditoria/api/estadisticas', methods=['GET'])
def obtener_estadisticas_auditoria():
    """
    API: Obtiene estadísticas de la auditoría
    """
    try:
        query = """
        SELECT 
            COUNT(*) AS TotalRegistros,
            COUNT(CASE WHEN Operacion = 'INSERT' THEN 1 END) AS TotalInserts,
            COUNT(CASE WHEN Operacion = 'UPDATE' THEN 1 END) AS TotalUpdates,
            COUNT(CASE WHEN Operacion = 'DELETE' THEN 1 END) AS TotalDeletes,
            MIN(Fecha) AS PrimeraAuditoria,
            MAX(Fecha) AS UltimaAuditoria,
            COUNT(DISTINCT Usuario) AS TotalUsuarios
        FROM AUDITORIA_DONACIONES
        """
        
        # Ejecutar query (esto maneja la conexión internamente)
        results = db.execute_query(query)
        
        if results and len(results) > 0:
            row = results[0]
            return jsonify({
                'success': True,
                'data': {
                    'total_registros': row['TotalRegistros'],
                    'total_inserts': row['TotalInserts'],
                    'total_updates': row['TotalUpdates'],
                    'total_deletes': row['TotalDeletes'],
                    'primera_auditoria': row['PrimeraAuditoria'].isoformat() if row['PrimeraAuditoria'] else None,
                    'ultima_auditoria': row['UltimaAuditoria'].isoformat() if row['UltimaAuditoria'] else None,
                    'total_usuarios': row['TotalUsuarios']
                }
            })
        
        return jsonify({'success': False, 'error': 'No hay datos'}), 404
        
    except Exception as e:
        logger.error(f"Error obteniendo estadísticas de auditoría: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
