"""
Repositorio de Estadísticas - CAPA DE INFRAESTRUCTURA
Acceso a funciones y vistas de estadísticas de la base de datos
"""
from typing import Dict, List, Optional
import logging

from app.infrastructure.database.connection import db

logger = logging.getLogger(__name__)


class EstadisticasRepository:
    """Repositorio para obtener estadísticas usando funciones y vistas de la BD"""
    
    def __init__(self):
        self.db = db
    
    def obtener_estadisticas_donante(self, donante_id: int) -> Dict:
        """
        Obtiene estadísticas completas de un donante usando funciones de la BD
        
        Usa las funciones:
        - fn_NumeroDonaciones: Cuenta total de donaciones
        - fn_TotalDonadoPorDonante: Suma de montos donados en PEN
        
        Returns:
            Diccionario con estadísticas del donante
        """
        try:
            query = """
            SELECT 
                dbo.fn_NumeroDonaciones(?) AS TotalDonaciones,
                dbo.fn_TotalDonadoPorDonante(?) AS TotalDonado
            """
            
            result = self.db.execute_query(query, (donante_id, donante_id))
            
            if result and len(result) > 0:
                row = result[0]  # Es un diccionario
                return {
                    'total_donaciones': row['TotalDonaciones'] or 0,
                    'total_donado': float(row['TotalDonado']) if row['TotalDonado'] else 0.0,
                    'moneda': 'PEN'
                }
            
            return {
                'total_donaciones': 0,
                'total_donado': 0.0,
                'moneda': 'PEN'
            }
            
        except Exception as e:
            logger.error(f"Error obteniendo estadísticas del donante {donante_id}: {e}")
            raise
    
    def obtener_resumen_donante_vista(self, donante_id: int) -> Optional[Dict]:
        """
        Obtiene el resumen del donante desde la vista vw_DonacionesPorDonante
        
        Returns:
            Diccionario con información del donante y resumen de donaciones
        """
        try:
            query = """
            SELECT 
                DonanteID,
                NombreCompleto,
                TipoDonante,
                NumeroDocumento,
                TotalDonaciones,
                TotalMonetario,
                PrimeraDonacion,
                UltimaDonacion
            FROM vw_DonacionesPorDonante
            WHERE DonanteID = ?
            """
            
            result = self.db.execute_query(query, (donante_id,))
            
            if result and len(result) > 0:
                row = result[0]  # Es un diccionario
                return {
                    'donante_id': row['DonanteID'],
                    'nombre_completo': row['NombreCompleto'],
                    'tipo_donante': row['TipoDonante'],
                    'numero_documento': row['NumeroDocumento'],
                    'total_donaciones': row['TotalDonaciones'] or 0,
                    'total_monetario': float(row['TotalMonetario']) if row['TotalMonetario'] else 0.0,
                    'primera_donacion': row['PrimeraDonacion'].isoformat() if row['PrimeraDonacion'] else None,
                    'ultima_donacion': row['UltimaDonacion'].isoformat() if row['UltimaDonacion'] else None
                }
            
            return None
            
        except Exception as e:
            logger.error(f"Error obteniendo resumen del donante {donante_id} desde vista: {e}")
            raise
    
    def obtener_inventario_disponible(self, limit: int = 50) -> List[Dict]:
        """
        Obtiene el inventario disponible desde la vista vw_InventarioDisponible
        
        Returns:
            Lista de donaciones en especie disponibles con alertas de vencimiento
        """
        try:
            query = f"""
            SELECT TOP ({limit})
                TipoDonacion,
                Categoria,
                DonacionID,
                DescripcionDetalle,
                Cantidad,
                UnidadMedida,
                FechaDonacion,
                FechaVencimiento,
                EstadoDonacion,
                AlertaVencimiento,
                Donante
            FROM vw_InventarioDisponible
            ORDER BY FechaDonacion DESC
            """
            
            result = self.db.execute_query(query)
            
            results = []
            for row in result:  # row es un diccionario
                results.append({
                    'tipo_donacion': row['TipoDonacion'],
                    'categoria': row['Categoria'],
                    'donacion_id': row['DonacionID'],
                    'descripcion': row['DescripcionDetalle'],
                    'cantidad': float(row['Cantidad']) if row['Cantidad'] else 0.0,
                    'unidad_medida': row['UnidadMedida'],
                    'fecha_donacion': row['FechaDonacion'].isoformat() if row['FechaDonacion'] else None,
                    'fecha_vencimiento': row['FechaVencimiento'].isoformat() if row['FechaVencimiento'] else None,
                    'estado': row['EstadoDonacion'],
                    'alerta_vencimiento': row['AlertaVencimiento'],
                    'donante': row['Donante']
                })
            
            return results
            
        except Exception as e:
            logger.error(f"Error obteniendo inventario disponible: {e}")
            raise
    
    def obtener_estadisticas_generales(self) -> Dict:
        """
        Obtiene estadísticas generales del sistema usando el procedimiento almacenado
        sp_EstadisticasGenerales
        
        Returns:
            Diccionario con estadísticas generales del sistema
        """
        try:
            query = "EXEC sp_EstadisticasGenerales"
            
            result = self.db.execute_query(query)
            
            estadisticas = {}
            if result and len(result) > 0:
                row = result[0]  # Es un diccionario
                estadisticas = {
                    'total_donantes': row[list(row.keys())[0]] or 0,
                    'total_beneficiarios': row[list(row.keys())[1]] or 0,
                    'total_donaciones': row[list(row.keys())[2]] or 0,
                    'total_entregas': row[list(row.keys())[3]] or 0,
                    'monto_total_recaudado': float(row[list(row.keys())[4]]) if row[list(row.keys())[4]] else 0.0
                }
            
            return estadisticas
            
        except Exception as e:
            logger.error(f"Error obteniendo estadísticas generales: {e}")
            raise
    
    def obtener_top_donantes(self, top: int = 10) -> List[Dict]:
        """
        Obtiene los top donantes usando la función fn_TopDonantes
        
        Args:
            top: Número de donantes a obtener
            
        Returns:
            Lista de top donantes con sus totales donados
        """
        try:
            query = """
            SELECT 
                DonanteID,
                NombreCompleto,
                TipoDonante,
                TotalDonaciones,
                TotalDonado
            FROM dbo.fn_TopDonantes(?)
            """
            
            result = self.db.execute_query(query, (top,))
            
            results = []
            for row in result:  # row es un diccionario
                results.append({
                    'donante_id': row['DonanteID'],
                    'nombre_completo': row['NombreCompleto'],
                    'tipo_donante': row['TipoDonante'],
                    'total_donaciones': row['TotalDonaciones'] or 0,
                    'total_donado': float(row['TotalDonado']) if row['TotalDonado'] else 0.0
                })
            
            return results
            
        except Exception as e:
            logger.error(f"Error obteniendo top donantes: {e}")
            raise
