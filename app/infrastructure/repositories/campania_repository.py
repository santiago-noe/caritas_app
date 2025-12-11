"""
Repositorio de Campañas - NUEVA ESTRUCTURA BD
"""
from typing import List, Optional, Dict
from datetime import datetime, date
import logging

from app.infrastructure.database.connection import db

logger = logging.getLogger(__name__)


class CampaniaRepository:
    """Repositorio para operaciones CRUD de Campañas"""
    
    def __init__(self):
        self.db = db
    
    def crear(
        self,
        id_institucion: int,
        nombre: str,
        tipo: str,
        fecha_inicio: date,
        fecha_fin: date = None,
        descripcion: str = None,
        objetivo: str = None,
        meta_monto: float = None,
        usuario_registro: str = None
    ) -> int:
        """Crea una nueva campaña"""
        try:
            cursor = self.db.get_cursor()
            
            cursor.execute("""
                INSERT INTO CAMPANIA (
                    Id_institucion, Nombre, Tipo, FechaInicio, FechaFin,
                    Descripcion, Objetivo, MetaMonto, Estado, UsuarioRegistro
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'Activa', ?);
                
                SELECT CAST(SCOPE_IDENTITY() AS INT) AS Id_campania;
            """, (
                id_institucion, nombre, tipo, fecha_inicio, fecha_fin,
                descripcion, objetivo, meta_monto, usuario_registro
            ))
            
            if cursor.nextset():
                row = cursor.fetchone()
                if row:
                    campania_id = int(row[0])
                    self.db.connection.commit()
                    cursor.close()
                    logger.info(f"Campaña creada con ID: {campania_id}")
                    return campania_id
            
            raise Exception("No se pudo crear la campaña")
            
        except Exception as e:
            logger.error(f"Error creando campaña: {e}")
            if self.db.connection:
                self.db.connection.rollback()
            raise
    
    def obtener_por_id(self, campania_id: int) -> Optional[Dict]:
        """Obtiene una campaña por su ID"""
        try:
            query = """
            SELECT 
                c.*,
                i.Nombre as institucion_nombre
            FROM CAMPANIA c
            LEFT JOIN INSTITUCION i ON c.Id_institucion = i.Id_institucion
            WHERE c.Id_campania = ?
            """
            results = self.db.execute_query(query, (campania_id,))
            
            if results:
                return results[0]
            return None
            
        except Exception as e:
            logger.error(f"Error obteniendo campaña {campania_id}: {e}")
            raise
    
    def listar_todas(self, activas_solo: bool = False) -> List[Dict]:
        """
        Lista todas las campañas con estadísticas calculadas
        
        INTEGRACIÓN: Usa funciones de BD para cálculos:
        - fn_TotalRecaudadoCampania: Suma total recaudado
        - fn_PorcentajeMetaCampania: Porcentaje de avance
        """
        try:
            where_clause = "WHERE c.Estado = 'Activa'" if activas_solo else ""
            
            query = f"""
            SELECT 
                c.Id_campania,
                c.Nombre,
                c.Tipo,
                c.FechaInicio,
                c.FechaFin,
                c.Estado,
                c.MetaMonto,
                c.MontoRecaudado,
                i.Nombre as institucion_nombre,
                dbo.fn_TotalRecaudadoCampania(c.Id_campania) AS TotalRecaudado,
                dbo.fn_PorcentajeMetaCampania(c.Id_campania) AS PorcentajeAvance,
                dbo.fn_DiasRestantesCampania(c.Id_campania) AS DiasRestantes
            FROM CAMPANIA c
            LEFT JOIN INSTITUCION i ON c.Id_institucion = i.Id_institucion
            {where_clause}
            ORDER BY c.FechaInicio DESC
            """
            results = self.db.execute_query(query)
            return results
            
        except Exception as e:
            logger.error(f"Error listando campañas: {e}")
            raise
    
    def listar_activas(self) -> List[Dict]:
        """Lista solo las campañas activas"""
        return self.listar_todas(activas_solo=True)
    
    def actualizar_monto_recaudado(self, campania_id: int) -> bool:
        """Actualiza el monto recaudado de una campaña sumando las donaciones"""
        try:
            query = """
            UPDATE CAMPANIA
            SET MontoRecaudado = (
                SELECT ISNULL(SUM(Monto), 0)
                FROM DONACION
                WHERE Id_campania = ? AND Tipo = 'Efectivo'
            )
            WHERE Id_campania = ?
            """
            affected = self.db.execute_non_query(query, (campania_id, campania_id))
            return affected > 0
            
        except Exception as e:
            logger.error(f"Error actualizando monto recaudado de campaña {campania_id}: {e}")
            raise
    
    def obtener_estadisticas(self, campania_id: int) -> Dict:
        """
        Obtiene estadísticas de una campaña
        
        INTEGRACIÓN: Usa funciones de BD para cálculos precisos:
        - fn_TotalRecaudadoCampania
        - fn_PorcentajeMetaCampania
        - fn_BeneficiariosAtendidosCampania
        """
        try:
            query = """
            SELECT 
                COUNT(DISTINCT d.Id_donante) as total_donantes,
                COUNT(d.Id_donacion) as total_donaciones,
                ISNULL(SUM(CASE WHEN d.Tipo = 'Efectivo' THEN d.Monto ELSE 0 END), 0) as monto_total,
                COUNT(CASE WHEN d.Tipo = 'Efectivo' THEN 1 END) as donaciones_monetarias,
                COUNT(CASE WHEN d.Tipo != 'Efectivo' THEN 1 END) as donaciones_especie,
                (SELECT COUNT(*) FROM DISTRIBUCION WHERE Id_campania = ?) as distribuciones,
                CASE 
                    WHEN c.MetaMonto IS NOT NULL AND c.MetaMonto > 0 
                    THEN (ISNULL(SUM(CASE WHEN d.Tipo = 'Efectivo' THEN d.Monto ELSE 0 END), 0) * 100.0 / c.MetaMonto)
                    ELSE 0 
                END AS porcentaje_avance,
                (SELECT COUNT(DISTINCT Id_beneficiario) FROM DISTRIBUCION WHERE Id_campania = ?) AS beneficiarios_atendidos
            FROM DONACION d
            LEFT JOIN CAMPANIA c ON d.Id_campania = c.Id_campania
            WHERE d.Id_campania = ?
            GROUP BY c.MetaMonto
            """
            results = self.db.execute_query(query, (campania_id, campania_id, campania_id))
            
            if results and len(results) > 0:
                return results[0]
            else:
                return {
                    'total_donantes': 0,
                    'total_donaciones': 0,
                    'monto_total': 0.0,
                    'donaciones_monetarias': 0,
                    'donaciones_especie': 0,
                    'distribuciones': 0,
                    'porcentaje_avance': 0.0,
                    'beneficiarios_atendidos': 0
                }
                
        except Exception as e:
            logger.error(f"Error obteniendo estadísticas de campaña {campania_id}: {e}")
            return {
                'total_donantes': 0,
                'total_donaciones': 0,
                'monto_total': 0.0,
                'donaciones_monetarias': 0,
                'donaciones_especie': 0,
                'distribuciones': 0,
                'porcentaje_avance': 0.0,
                'beneficiarios_atendidos': 0
            }


# Instancia global
campania_repository = CampaniaRepository()
