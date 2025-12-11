"""
Repositorio de Donaciones - CAPA DE INFRAESTRUCTURA
Acceso a datos de donaciones usando SQL Server
"""
from typing import List, Optional, Dict
from datetime import datetime, date
import logging

from app.infrastructure.database.connection import db
from app.domain.models.donacion import Donacion

logger = logging.getLogger(__name__)


class DonacionRepository:
    """Repositorio para operaciones CRUD de Donaciones"""
    
    def __init__(self):
        self.db = db
    
    def crear_donacion_monetaria(
        self,
        donante_id: int,
        tipo_donacion_id: int,
        monto_efectivo: float,
        moneda: str = 'PEN',
        metodo_recepcion: str = None,
        id_transaccion: str = None,
        url_comprobante: str = None,
        campana_id: int = None,
        numero_recibo: str = None,
        observaciones: str = None,
        usuario_registro: str = None
    ) -> int:
        """
        Crea una nueva donación monetaria usando el SP
        
        Returns:
            ID de la donación creada
        """
        try:
            # Generar número de recibo único (formato: REC-YYYYMMDD-HHMMSS-RANDOM)
            from datetime import datetime
            import random
            timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
            random_num = random.randint(1000, 9999)
            numero_recibo_generado = f"REC-{timestamp}-{random_num}"
            
            # Usar INSERT directo con SCOPE_IDENTITY en el mismo batch
            cursor = self.db.get_cursor()
            
            # Ejecutar INSERT y SELECT en el mismo batch
            cursor.execute("""
                INSERT INTO Donaciones (
                    DonanteID, CampañaID, TipoDonacionID, MontoEfectivo, 
                    Moneda, MetodoRecepcion, ID_Transaccion, URL_Comprobante,
                    NumeroRecibo, Observaciones, UsuarioRegistro, EstadoDonacion,
                    FechaDonacion
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Recibida', GETDATE());
                
                SELECT CAST(SCOPE_IDENTITY() AS INT) AS DonacionID;
            """, (
                donante_id, campana_id, tipo_donacion_id, monto_efectivo,
                moneda, metodo_recepcion, id_transaccion, url_comprobante,
                numero_recibo_generado, observaciones, usuario_registro
            ))
            
            # Avanzar al siguiente resultset (el SELECT)
            if cursor.nextset():
                row = cursor.fetchone()
                if row:
                    donacion_id = int(row[0])
                    self.db.connection.commit()
                    cursor.close()
                    logger.info(f"Donación monetaria creada con ID: {donacion_id}, Recibo: {numero_recibo_generado}")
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
        tipo_donacion_id: int,
        cantidad: float,
        unidad_medida: str,
        descripcion_detalle: str,
        fecha_vencimiento: date = None,
        id_envio_encomienda: int = None,
        campana_id: int = None,
        numero_recibo: str = None,
        observaciones: str = None,
        usuario_registro: str = None
    ) -> int:
        """
        Crea una nueva donación en especie usando el SP
        
        Returns:
            ID de la donación creada
        """
        try:
            # Generar número de recibo único (formato: REC-YYYYMMDD-HHMMSS-RANDOM)
            from datetime import datetime
            import random
            timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
            random_num = random.randint(1000, 9999)
            numero_recibo_generado = f"REC-{timestamp}-{random_num}"
            
            # Usar INSERT directo con SCOPE_IDENTITY en el mismo batch
            cursor = self.db.get_cursor()
            
            # Ejecutar INSERT y SELECT en el mismo batch
            cursor.execute("""
                INSERT INTO Donaciones (
                    DonanteID, CampañaID, TipoDonacionID, Cantidad, UnidadMedida,
                    DescripcionDetalle, FechaVencimiento, ID_EnvioEncomienda,
                    NumeroRecibo, Observaciones, UsuarioRegistro, EstadoDonacion,
                    FechaDonacion
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Recibida', GETDATE());
                
                SELECT CAST(SCOPE_IDENTITY() AS INT) AS DonacionID;
            """, (
                donante_id, campana_id, tipo_donacion_id, cantidad,
                unidad_medida, descripcion_detalle, fecha_vencimiento,
                id_envio_encomienda, numero_recibo_generado, observaciones, usuario_registro
            ))
            
            # Avanzar al siguiente resultset (el SELECT)
            if cursor.nextset():
                row = cursor.fetchone()
                if row:
                    donacion_id = int(row[0])
                    self.db.connection.commit()
                    cursor.close()
                    logger.info(f"Donación en especie creada con ID: {donacion_id}, Recibo: {numero_recibo_generado}")
                    return donacion_id
            
            self.db.connection.rollback()
            cursor.close()
            raise Exception("No se pudo obtener el ID de la donación creada")
            
        except Exception as e:
            logger.error(f"Error creando donación en especie: {e}")
            raise
    
    def obtener_por_id(self, donacion_id: int) -> Optional[Donacion]:
        """Obtiene una donación por su ID"""
        try:
            query = """
            SELECT * FROM Donaciones WHERE DonacionID = ?
            """
            results = self.db.execute_query(query, (donacion_id,))
            
            if results:
                return Donacion.from_dict(results[0])
            return None
            
        except Exception as e:
            logger.error(f"Error obteniendo donación {donacion_id}: {e}")
            raise
    
    def listar_todas(self, limite: int = 100) -> List[Dict]:
        """Lista todas las donaciones con nombres de donante y tipo"""
        try:
            query = """
            SELECT TOP (?)
                d.DonacionID as id,
                d.FechaDonacion as fecha_donacion,
                d.DonanteID as donante_id,
                CASE 
                    WHEN don.TipoDonante = 'Empresa' THEN don.Nombre
                    ELSE don.Nombre + ' ' + ISNULL(don.Apellido, '')
                END as donante_nombre,
                dt.Nombre as tipo_donacion,
                d.MontoEfectivo as monto_efectivo,
                d.Moneda as moneda,
                d.Cantidad as cantidad,
                d.UnidadMedida as unidad_medida,
                d.DescripcionDetalle as descripcion,
                d.EstadoDonacion as estado
            FROM Donaciones d
            LEFT JOIN Donantes don ON d.DonanteID = don.DonanteID
            LEFT JOIN TiposDonacion dt ON d.TipoDonacionID = dt.TipoDonacionID
            ORDER BY d.FechaDonacion DESC
            """
            results = self.db.execute_query(query, (limite,))
            return results
            
        except Exception as e:
            logger.error(f"Error listando donaciones: {e}")
            raise
    
    def listar_por_donante(self, donante_id: int) -> List[Donacion]:
        """Lista donaciones de un donante específico"""
        try:
            query = """
            SELECT * FROM Donaciones 
            WHERE DonanteID = ?
            ORDER BY FechaDonacion DESC
            """
            results = self.db.execute_query(query, (donante_id,))
            
            return [Donacion.from_dict(row) for row in results]
            
        except Exception as e:
            logger.error(f"Error listando donaciones del donante {donante_id}: {e}")
            raise
    
    def listar_por_campana(self, campana_id: int) -> List[Donacion]:
        """Lista donaciones de una campaña específica"""
        try:
            query = """
            SELECT * FROM Donaciones 
            WHERE CampañaID = ?
            ORDER BY FechaDonacion DESC
            """
            results = self.db.execute_query(query, (campana_id,))
            
            return [Donacion.from_dict(row) for row in results]
            
        except Exception as e:
            logger.error(f"Error listando donaciones de la campaña {campana_id}: {e}")
            raise
    
    def obtener_donaciones_con_transparencia(self) -> List[Dict]:
        """Obtiene donaciones monetarias con información de transparencia"""
        try:
            query = """
            SELECT 
                d.DonacionID,
                d.FechaDonacion,
                dt.Nombre as TipoDonacion,
                d.MontoEfectivo,
                d.Moneda,
                d.MetodoRecepcion,
                d.NumeroRecibo,
                c.NombreCampaña as NombreCampana,
                d.EstadoDonacion
            FROM Donaciones d
            LEFT JOIN TiposDonacion dt ON d.TipoDonacionID = dt.TipoDonacionID
            LEFT JOIN Campañas c ON d.CampañaID = c.CampañaID
            WHERE d.MontoEfectivo IS NOT NULL AND d.MontoEfectivo > 0
            ORDER BY d.FechaDonacion DESC
            """
            return self.db.execute_query(query)
            
        except Exception as e:
            logger.error(f"Error obteniendo donaciones con transparencia: {e}")
            raise
    
    def obtener_inventario_disponible(self) -> List[Dict]:
        """Obtiene inventario de donaciones en especie (todas, con disponibilidad calculada)"""
        try:
            query = """
            SELECT 
                d.DonacionID,
                dt.Nombre as TipoDonacion,
                d.Cantidad,
                d.UnidadMedida,
                d.DescripcionDetalle,
                d.FechaVencimiento,
                d.EstadoDonacion,
                d.FechaDonacion,
                ISNULL((SELECT SUM(de.Cantidad) 
                        FROM DetalleEntrega de 
                        INNER JOIN Entregas e ON de.EntregaID = e.EntregaID
                        WHERE de.DonacionID = d.DonacionID), 0) as CantidadEntregada,
                (d.Cantidad - ISNULL((SELECT SUM(de.Cantidad) 
                                      FROM DetalleEntrega de 
                                      INNER JOIN Entregas e ON de.EntregaID = e.EntregaID
                                      WHERE de.DonacionID = d.DonacionID), 0)) as CantidadDisponible
            FROM Donaciones d
            LEFT JOIN TiposDonacion dt ON d.TipoDonacionID = dt.TipoDonacionID
            WHERE d.Cantidad IS NOT NULL 
              AND d.Cantidad > 0
            ORDER BY d.FechaVencimiento ASC, d.FechaDonacion DESC
            """
            return self.db.execute_query(query)
            
        except Exception as e:
            logger.error(f"Error obteniendo inventario: {e}")
            raise
    
    def actualizar_estado(self, donacion_id: int, nuevo_estado: str) -> bool:
        """Actualiza el estado de una donación"""
        try:
            query = """
            UPDATE Donaciones 
            SET EstadoDonacion = ? 
            WHERE DonacionID = ?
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
                (SELECT COUNT(DISTINCT DonanteID) FROM Donaciones) as TotalDonantes,
                (SELECT COUNT(*) FROM Donaciones) as TotalDonaciones,
                (SELECT ISNULL(SUM(MontoEfectivo), 0) FROM Donaciones WHERE MontoEfectivo IS NOT NULL) as MontoTotal,
                (SELECT COUNT(*) FROM Beneficiarios WHERE Activo = 1) as BeneficiariosActivos,
                (SELECT COUNT(*) FROM Entregas) as TotalEntregas,
                (SELECT COUNT(*) FROM Donaciones WHERE EstadoDonacion IN ('Disponible', 'Confirmada', 'En Stock')) as DonacionesDisponibles
            """
            result = self.db.execute_query(query)
            
            if result and len(result) > 0:
                row = result[0]
                return {
                    'donantes_activos': row.get('TotalDonantes', 0) or 0,
                    'total_donaciones': row.get('TotalDonaciones', 0) or 0,
                    'monto_total': float(row.get('MontoTotal', 0) or 0),
                    'beneficiarios_activos': row.get('BeneficiariosActivos', 0) or 0,
                    'entregas_realizadas': row.get('TotalEntregas', 0) or 0,
                    'donaciones_disponibles': row.get('DonacionesDisponibles', 0) or 0
                }
            else:
                return {
                    'donantes_activos': 0,
                    'total_donaciones': 0,
                    'monto_total': 0,
                    'beneficiarios_activos': 0,
                    'entregas_realizadas': 0,
                    'donaciones_disponibles': 0
                }
            
        except Exception as e:
            logger.error(f"Error obteniendo estadísticas generales: {e}")
            return {
                'donantes_activos': 0,
                'total_donaciones': 0,
                'monto_total': 0,
                'beneficiarios_activos': 0,
                'entregas_realizadas': 0,
                'donaciones_disponibles': 0
            }

    def obtener_datos_campana(self, campana_id: int) -> Dict:
        """Obtiene datos e información de una campaña específica"""
        try:
            query = """
            SELECT 
                c.CampañaID,
                c.NombreCampaña,
                c.Descripcion,
                c.FechaInicio,
                c.FechaFin,
                c.MetaMonetaria,
                c.MontoRecaudado,
                c.Estado,
                c.Responsable,
                COUNT(DISTINCT d.DonacionID) as TotalDonaciones,
                COUNT(DISTINCT d.DonanteID) as NumDonantes,
                SUM(CASE WHEN d.MontoEfectivo IS NOT NULL THEN d.MontoEfectivo ELSE 0 END) as MontoTotal
            FROM Campañas c
            LEFT JOIN Donaciones d ON c.CampañaID = d.CampañaID
            WHERE c.CampañaID = ?
            GROUP BY c.CampañaID, c.NombreCampaña, c.Descripcion, c.FechaInicio, 
                     c.FechaFin, c.MetaMonetaria, c.MontoRecaudado, c.Estado, c.Responsable
            """
            results = self.db.execute_query(query, (campana_id,))
            
            if results and len(results) > 0:
                row = results[0]
                return {
                    'campana_id': row.get('CampañaID'),
                    'nombre': row.get('NombreCampaña'),
                    'descripcion': row.get('Descripcion'),
                    'fecha_inicio': row.get('FechaInicio'),
                    'fecha_fin': row.get('FechaFin'),
                    'meta_monetaria': float(row.get('MetaMonetaria') or 0),
                    'monto_recaudado': float(row.get('MontoRecaudado') or 0),
                    'estado': row.get('Estado'),
                    'responsable': row.get('Responsable'),
                    'total_donaciones': row.get('TotalDonaciones') or 0,
                    'num_donantes': row.get('NumDonantes') or 0,
                    'monto_total': float(row.get('MontoTotal') or 0)
                }
            else:
                return None
                
        except Exception as e:
            logger.error(f"Error obteniendo datos de campaña {campana_id}: {e}")
            return None

