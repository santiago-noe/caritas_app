"""
Repositorio de Donaciones - NUEVA ESTRUCTURA BD
Acceso a datos usando tablas: DONACION, BIEN, CAMPANIA
"""
from typing import List, Optional, Dict
from datetime import datetime, date
import logging

from app.infrastructure.database.connection import db
from app.domain.models.donacion import Donacion

logger = logging.getLogger(__name__)


class DonacionRepository:
    """Repositorio para operaciones CRUD de Donaciones - Nueva BD"""
    
    def __init__(self):
        self.db = db
    
    def crear_donacion_monetaria(
        self,
        donante_id: int,
        campana_id: int,
        monto: float,
        metodo_pago: str = None,
        comprobante: str = None,
        descripcion: str = None,
        usuario_registro: str = None
    ) -> int:
        """
        Crea una nueva donación monetaria en tabla DONACION
        
        Returns:
            ID de la donación creada
        """
        try:
            cursor = self.db.get_cursor()
            
            # INSERT en tabla DONACION
            cursor.execute("""
                INSERT INTO DONACION (
                    Id_campania, Id_donante, Fecha, Tipo, Monto,
                    Descripcion, Comprobante, MetodoPago, Estado,
                    UsuarioRegistro
                )
                VALUES (?, ?, CAST(GETDATE() AS DATE), 'Efectivo', ?, ?, ?, ?, 'Recibida', ?);
                
                SELECT CAST(SCOPE_IDENTITY() AS INT) AS Id_donacion;
            """, (
                campana_id, donante_id, monto, descripcion,
                comprobante, metodo_pago, usuario_registro
            ))
            
            # Obtener ID generado
            if cursor.nextset():
                row = cursor.fetchone()
                if row:
                    donacion_id = int(row[0])
                    self.db.connection.commit()
                    cursor.close()
                    logger.info(f"Donación monetaria creada con ID: {donacion_id}")
                    return donacion_id
            
            self.db.connection.rollback()
            cursor.close()
            raise Exception("No se pudo obtener el ID de la donación creada")
            
        except Exception as e:
            logger.error(f"Error creando donación monetaria: {e}")
            raise
    
    def crear_donacion_especie(
        self,
        donante_id: int,
        campana_id: int,
        almacen_id: int,
        tipo: str,
        bienes: List[Dict],
        descripcion: str = None,
        usuario_registro: str = None
    ) -> int:
        """
        Crea una donación en especie con sus bienes asociados
        
        Args:
            bienes: Lista de dicts con {categoria, nombre, cantidad, unidad_medida, valor_estimado, fecha_vencimiento}
        
        Returns:
            ID de la donación creada
        """
        try:
            cursor = self.db.get_cursor()
            
            # 1. Crear DONACION
            cursor.execute("""
                INSERT INTO DONACION (
                    Id_campania, Id_donante, Fecha, Tipo,
                    Descripcion, Estado, UsuarioRegistro
                )
                VALUES (?, ?, CAST(GETDATE() AS DATE), ?, ?, 'Recibida', ?);
                
                SELECT CAST(SCOPE_IDENTITY() AS INT) AS Id_donacion;
            """, (campana_id, donante_id, tipo, descripcion, usuario_registro))
            
            # Obtener ID de donación
            if cursor.nextset():
                row = cursor.fetchone()
                if row:
                    donacion_id = int(row[0])
                else:
                    raise Exception("No se pudo obtener ID de donación")
            else:
                raise Exception("No se pudo obtener ID de donación")
            
            # 2. Crear BIENes asociados
            for bien in bienes:
                cursor.execute("""
                    INSERT INTO BIEN (
                        Id_donacion, Id_almacen, Categoria, Nombre,
                        Cantidad, UnidadMedida, ValorEstimado,
                        FechaVencimiento, Estado
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'Disponible')
                """, (
                    donacion_id,
                    almacen_id,
                    bien.get('categoria', 'Otro'),
                    bien.get('nombre'),
                    bien.get('cantidad', 1),
                    bien.get('unidad_medida', 'Unidad'),
                    bien.get('valor_estimado', 0),
                    bien.get('fecha_vencimiento')
                ))
            
            self.db.connection.commit()
            cursor.close()
            logger.info(f"Donación en especie creada con ID: {donacion_id}, {len(bienes)} bienes")
            return donacion_id
            
        except Exception as e:
            if self.db.connection:
                self.db.connection.rollback()
            logger.error(f"Error creando donación en especie: {e}")
            raise
    
    def obtener_por_id(self, donacion_id: int) -> Optional[Dict]:
        """Obtiene una donación por su ID con información completa"""
        try:
            query = """
            SELECT 
                d.Id_donacion,
                d.Id_campania,
                d.Id_donante,
                d.Fecha,
                d.Tipo,
                d.Monto,
                d.Descripcion,
                d.Comprobante,
                d.MetodoPago,
                d.Estado,
                d.FechaRegistro,
                d.UsuarioRegistro,
                don.Nombre as donante_nombre,
                c.Nombre as campania_nombre
            FROM DONACION d
            LEFT JOIN DONANTE don ON d.Id_donante = don.Id_donante
            LEFT JOIN CAMPANIA c ON d.Id_campania = c.Id_campania
            WHERE d.Id_donacion = ?
            """
            results = self.db.execute_query(query, (donacion_id,))
            
            if results:
                return results[0]
            return None
            
        except Exception as e:
            logger.error(f"Error obteniendo donación {donacion_id}: {e}")
            raise
    
    def listar_todas(self, limite: int = 100) -> List[Dict]:
        """Lista todas las donaciones con información completa"""
        try:
            if not self.db.connection:
                self.db.connect()
            
            cursor = self.db.connection.cursor()
            
            query = """
            SELECT TOP (?)
                d.Id_donacion as id,
                d.Fecha as fecha_donacion,
                d.Id_donante as donante_id,
                don.Nombre as donante_nombre,
                d.Tipo as tipo_donacion,
                d.Monto as monto_efectivo,
                'PEN' as moneda,
                d.Descripcion as descripcion,
                d.Estado as estado,
                c.Nombre as campania_nombre
            FROM DONACION d
            LEFT JOIN DONANTE don ON d.Id_donante = don.Id_donante
            LEFT JOIN CAMPANIA c ON d.Id_campania = c.Id_campania
            ORDER BY d.Fecha DESC, d.FechaRegistro DESC
            """
            
            cursor.execute(query, (limite,))
            columns = [column[0] for column in cursor.description]
            results = []
            
            for row in cursor.fetchall():
                results.append(dict(zip(columns, row)))
            
            cursor.close()
            return results
            
        except Exception as e:
            logger.error(f"Error listando donaciones: {e}")
            # Retornar lista vacía en lugar de lanzar excepción
            return []
    
    def listar_por_donante(self, donante_id: int) -> List[Dict]:
        """Lista donaciones de un donante específico"""
        cursor = None
        try:
            # Asegurar conexión activa
            if not self.db.connection:
                self.db.connect()
            
            cursor = self.db.connection.cursor()
            
            query = """
            SELECT 
                d.Id_donacion,
                d.Fecha,
                d.Tipo,
                d.Monto,
                d.Descripcion,
                d.Estado,
                d.Comprobante,
                d.MetodoPago,
                c.Nombre as campania_nombre,
                c.Id_campania
            FROM DONACION d
            LEFT JOIN CAMPANIA c ON d.Id_campania = c.Id_campania
            WHERE d.Id_donante = ?
            ORDER BY d.Fecha DESC
            """
            
            cursor.execute(query, (donante_id,))
            columns = [column[0] for column in cursor.description]
            results = []
            
            for row in cursor.fetchall():
                results.append(dict(zip(columns, row)))
            
            return results
            
        except Exception as e:
            logger.error(f"Error listando donaciones del donante {donante_id}: {e}")
            # Resetear conexión si hay error
            self.db.connection = None
            # Retornar lista vacía en lugar de lanzar excepción
            return []
        finally:
            if cursor:
                try:
                    cursor.close()
                except:
                    pass
    
    def listar_por_campana(self, campana_id: int) -> List[Dict]:
        """Lista donaciones de una campaña específica"""
        try:
            query = """
            SELECT 
                d.*,
                don.Nombre as donante_nombre
            FROM DONACION d
            LEFT JOIN DONANTE don ON d.Id_donante = don.Id_donante
            WHERE d.Id_campania = ?
            ORDER BY d.Fecha DESC
            """
            results = self.db.execute_query(query, (campana_id,))
            return results
            
        except Exception as e:
            logger.error(f"Error listando donaciones de la campaña {campana_id}: {e}")
            raise
    
    def obtener_bienes_donacion(self, donacion_id: int) -> List[Dict]:
        """Obtiene los bienes asociados a una donación en especie"""
        try:
            query = """
            SELECT 
                b.Id_bien,
                b.Categoria,
                b.Nombre,
                b.Cantidad,
                b.UnidadMedida,
                b.ValorEstimado,
                b.FechaVencimiento,
                b.Estado,
                a.Nombre as almacen_nombre
            FROM BIEN b
            LEFT JOIN ALMACEN a ON b.Id_almacen = a.Id_almacen
            WHERE b.Id_donacion = ?
            ORDER BY b.FechaRegistro
            """
            results = self.db.execute_query(query, (donacion_id,))
            return results
            
        except Exception as e:
            logger.error(f"Error obteniendo bienes de donación {donacion_id}: {e}")
            raise
    
    def obtener_inventario_disponible(self) -> List[Dict]:
        """Obtiene inventario de bienes disponibles"""
        try:
            query = """
            SELECT 
                b.Id_bien,
                b.Categoria,
                b.Nombre,
                b.Cantidad,
                b.UnidadMedida,
                b.ValorEstimado,
                b.FechaVencimiento,
                b.Estado,
                a.Nombre as almacen_nombre,
                d.Fecha as fecha_donacion,
                don.Nombre as donante_nombre
            FROM BIEN b
            INNER JOIN DONACION d ON b.Id_donacion = d.Id_donacion
            LEFT JOIN ALMACEN a ON b.Id_almacen = a.Id_almacen
            LEFT JOIN DONANTE don ON d.Id_donante = don.Id_donante
            WHERE b.Estado = 'Disponible'
            ORDER BY 
                CASE WHEN b.FechaVencimiento IS NULL THEN 1 ELSE 0 END,
                b.FechaVencimiento ASC,
                d.Fecha DESC
            """
            results = self.db.execute_query(query)
            return results
            
        except Exception as e:
            logger.error(f"Error obteniendo inventario: {e}")
            raise Exception(f"No se pudo obtener el inventario: {e}")
    
    def actualizar_estado(self, donacion_id: int, nuevo_estado: str) -> bool:
        """Actualiza el estado de una donación"""
        try:
            query = """
            UPDATE DONACION 
            SET Estado = ? 
            WHERE Id_donacion = ?
            """
            affected = self.db.execute_non_query(query, (nuevo_estado, donacion_id))
            return affected > 0
            
        except Exception as e:
            logger.error(f"Error actualizando estado de donación {donacion_id}: {e}")
            raise
    
    def obtener_estadisticas_generales(self) -> Dict:
        """Obtiene estadísticas generales del sistema"""
        try:
            query = """
            SELECT 
                (SELECT COUNT(DISTINCT Id_donante) FROM DONACION) as TotalDonantes,
                (SELECT COUNT(*) FROM DONACION) as TotalDonaciones,
                (SELECT ISNULL(SUM(Monto), 0) FROM DONACION WHERE Tipo = 'Efectivo') as MontoTotal,
                (SELECT COUNT(*) FROM BENEFICIARIO WHERE Estado = 1) as BeneficiariosActivos,
                (SELECT COUNT(*) FROM DISTRIBUCION) as TotalDistribuciones,
                (SELECT COUNT(*) FROM BIEN WHERE Estado = 'Disponible') as BienesDisponibles
            """
            result = self.db.execute_query(query)
            
            if result and len(result) > 0:
                row = result[0]
                return {
                    'donantes_activos': row.get('TotalDonantes', 0) or 0,
                    'total_donaciones': row.get('TotalDonaciones', 0) or 0,
                    'monto_total': float(row.get('MontoTotal', 0) or 0),
                    'beneficiarios_activos': row.get('BeneficiariosActivos', 0) or 0,
                    'entregas_realizadas': row.get('TotalDistribuciones', 0) or 0,
                    'donaciones_disponibles': row.get('BienesDisponibles', 0) or 0
                }
            else:
                return {
                    'donantes_activos': 0,
                    'total_donaciones': 0,
                    'monto_total': 0.0,
                    'beneficiarios_activos': 0,
                    'entregas_realizadas': 0,
                    'donaciones_disponibles': 0
                }
            
        except Exception as e:
            logger.error(f"Error obteniendo estadísticas generales: {e}")
            return {
                'donantes_activos': 0,
                'total_donaciones': 0,
                'monto_total': 0.0,
                'beneficiarios_activos': 0,
                'entregas_realizadas': 0,
                'donaciones_disponibles': 0
            }
    
    def obtener_donaciones_por_campana(self, campana_id: int) -> Dict:
        """Obtiene estadísticas de donaciones de una campaña"""
        try:
            query = """
            SELECT 
                COUNT(*) as total_donaciones,
                COUNT(DISTINCT Id_donante) as total_donantes,
                SUM(CASE WHEN Tipo = 'Efectivo' THEN Monto ELSE 0 END) as monto_total,
                COUNT(CASE WHEN Tipo = 'Efectivo' THEN 1 END) as donaciones_monetarias,
                COUNT(CASE WHEN Tipo != 'Efectivo' THEN 1 END) as donaciones_especie
            FROM DONACION
            WHERE Id_campania = ?
            """
            result = self.db.execute_query(query, (campana_id,))
            
            if result and len(result) > 0:
                return result[0]
            else:
                return {
                    'total_donaciones': 0,
                    'total_donantes': 0,
                    'monto_total': 0.0,
                    'donaciones_monetarias': 0,
                    'donaciones_especie': 0
                }
                
        except Exception as e:
            logger.error(f"Error obteniendo donaciones de campaña {campana_id}: {e}")
            return {
                'total_donaciones': 0,
                'total_donantes': 0,
                'monto_total': 0.0,
                'donaciones_monetarias': 0,
                'donaciones_especie': 0
            }


# Instancia global del repositorio
donacion_repository = DonacionRepository()
