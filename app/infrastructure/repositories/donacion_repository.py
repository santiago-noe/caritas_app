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
        Crea una nueva donación monetaria usando el procedimiento almacenado sp_RegistrarDonacion
        
        INTEGRACIÓN: Usa sp_RegistrarDonacion que incluye:
        - Validación de campaña activa
        - Validación de donante activo
        - Actualización automática de MontoRecaudado en CAMPANIA
        - Los triggers de auditoría se ejecutan automáticamente
        
        Returns:
            ID de la donación creada
        """
        try:
            cursor = self.db.get_cursor()
            
            # Obtener fecha actual
            from datetime import date
            fecha_actual = date.today()
            
            # USAR PROCEDIMIENTO ALMACENADO sp_RegistrarDonacion
            # IMPORTANTE: Para donaciones monetarias, Tipo SIEMPRE es 'Efectivo' (restricción CK_Donacion_Tipo)
            cursor.execute("""
                SET NOCOUNT ON;
                DECLARE @Id_donacion INT;
                
                EXEC sp_RegistrarDonacion
                    @Id_campania = ?,
                    @Id_donante = ?,
                    @Fecha = ?,
                    @Tipo = 'Efectivo',
                    @Monto = ?,
                    @Descripcion = ?,
                    @Comprobante = ?,
                    @MetodoPago = ?,
                    @Id_donacion = @Id_donacion OUTPUT;
                
                SELECT @Id_donacion AS Id_donacion;
            """, (
                campana_id, donante_id, fecha_actual, monto, descripcion,
                comprobante, metodo_pago
            ))
            
            # Avanzar a través de resultados hasta encontrar el SELECT
            donacion_id = None
            while True:
                try:
                    row = cursor.fetchone()
                    if row and row[0]:
                        donacion_id = int(row[0])
                        break
                except Exception:
                    if not cursor.nextset():
                        break
            
            if donacion_id:
                self.db.connection.commit()
                cursor.close()
                logger.info(f"✓ Donación monetaria creada con sp_RegistrarDonacion - ID: {donacion_id}")
                return donacion_id
            
            self.db.connection.rollback()
            cursor.close()
            raise Exception("No se pudo obtener el ID de la donación creada")
            
        except Exception as e:
            logger.error(f"Error creando donación monetaria con SP: {e}")
            if self.db.connection:
                self.db.connection.rollback()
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
        
        INTEGRACIÓN: Usa sp_RegistrarDonacion y sp_RegistrarBien que incluyen:
        - Validación de campaña, donante y almacén
        - Los triggers de auditoría se ejecutan automáticamente
        
        Args:
            tipo: Debe ser uno de: 'Víveres', 'Ropa', 'Medicinas', 'Equipos', 'Otros'
            bienes: Lista de dicts con {categoria, nombre, cantidad, unidad_medida, valor_estimado, fecha_vencimiento}
        
        Returns:
            ID de la donación creada
        """
        try:
            cursor = self.db.get_cursor()
            
            # Obtener fecha actual
            from datetime import date
            fecha_actual = date.today()
            
            # VALIDAR TIPO - Restricción CHECK: 'Efectivo', 'Víveres', 'Ropa', 'Medicinas', 'Equipos', 'Otros'
            tipos_validos = ['Víveres', 'Ropa', 'Medicinas', 'Equipos', 'Otros']
            if tipo not in tipos_validos:
                # Intentar normalizar el tipo
                tipo_normalizado = tipo.strip()
                if tipo_normalizado not in tipos_validos:
                    logger.warning(f"Tipo '{tipo}' no válido, usando 'Otros'")
                    tipo = 'Otros'
                else:
                    tipo = tipo_normalizado
            
            logger.info(f"Creando donación en especie tipo '{tipo}'")
            
            # 1. Crear DONACION usando sp_RegistrarDonacion
            # Para donaciones en especie, Monto puede ser 0 o suma de valores estimados
            monto_total = sum([bien.get('valor_estimado', 0) for bien in bienes])
            
            cursor.execute("""
                DECLARE @Id_donacion INT;
                
                EXEC sp_RegistrarDonacion
                    @Id_campania = ?,
                    @Id_donante = ?,
                    @Fecha = ?,
                    @Tipo = ?,
                    @Monto = ?,
                    @Descripcion = ?,
                    @Comprobante = NULL,
                    @MetodoPago = NULL,
                    @Id_donacion = @Id_donacion OUTPUT;
                
                SELECT @Id_donacion AS Id_donacion;
            """, (campana_id, donante_id, fecha_actual, tipo, monto_total, descripcion))
            
            # Obtener el ID de la donación del último SELECT
            donacion_id = None
            while True:
                try:
                    row = cursor.fetchone()
                    if row and row[0]:
                        donacion_id = int(row[0])
                        break
                    # Si no hay más filas en este resultado, intentar el siguiente conjunto
                    if not cursor.nextset():
                        break
                except Exception as e:
                    logger.debug(f"Avanzando al siguiente conjunto de resultados: {e}")
                    try:
                        if not cursor.nextset():
                            break
                    except:
                        break
            
            if not donacion_id:
                raise Exception("No se pudo obtener ID de donación del procedimiento almacenado")
            
            logger.info(f"Donación en especie creada con ID: {donacion_id}, registrando {len(bienes)} bienes...")
            
            # 2. Crear BIENes usando sp_RegistrarBien
            bienes_creados = 0
            for bien in bienes:
                cursor.execute("""
                    DECLARE @Id_bien INT;
                    
                    EXEC sp_RegistrarBien
                        @Id_donacion = ?,
                        @Id_almacen = ?,
                        @Categoria = ?,
                        @Nombre = ?,
                        @Cantidad = ?,
                        @UnidadMedida = ?,
                        @ValorEstimado = ?,
                        @FechaVencimiento = ?,
                        @Id_bien = @Id_bien OUTPUT;
                    
                    SELECT @Id_bien AS Id_bien;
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
                
                # Consumir resultado del OUTPUT de manera segura
                bien_id = None
                while True:
                    try:
                        row = cursor.fetchone()
                        if row and row[0]:
                            bien_id = int(row[0])
                            bienes_creados += 1
                            break
                        if not cursor.nextset():
                            break
                    except Exception as e:
                        logger.debug(f"Avanzando resultados de sp_RegistrarBien: {e}")
                        try:
                            if not cursor.nextset():
                                break
                        except:
                            break
                
                if bien_id:
                    logger.debug(f"Bien '{bien.get('nombre')}' registrado con ID: {bien_id}")
            
            self.db.connection.commit()
            cursor.close()
            logger.info(f"✓ Donación en especie creada - ID: {donacion_id}, {bienes_creados} bienes registrados")
            return donacion_id
            
        except Exception as e:
            if self.db.connection:
                self.db.connection.rollback()
            logger.error(f"Error creando donación en especie con SPs: {e}")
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
                c.Nombre as campania_nombre,
                b.Cantidad as cantidad,
                b.UnidadMedida as unidad_medida,
                b.Categoria as categoria_bien
            FROM DONACION d
            LEFT JOIN DONANTE don ON d.Id_donante = don.Id_donante
            LEFT JOIN CAMPANIA c ON d.Id_campania = c.Id_campania
            LEFT JOIN BIEN b ON d.Id_donacion = b.Id_donacion
            ORDER BY d.Fecha DESC, d.FechaRegistro DESC
            """
            results = self.db.execute_query(query, (limite,))
            return results
            
        except Exception as e:
            logger.error(f"Error listando donaciones: {e}")
            raise Exception(f"No se pudieron listar las donaciones: {e}")
    
    def listar_por_donante(self, donante_id: int) -> List[Dict]:
        """Lista donaciones de un donante específico"""
        try:
            query = """
            SELECT 
                d.*,
                c.Nombre as campania_nombre
            FROM DONACION d
            LEFT JOIN CAMPANIA c ON d.Id_campania = c.Id_campania
            WHERE d.Id_donante = ?
            ORDER BY d.Fecha DESC
            """
            results = self.db.execute_query(query, (donante_id,))
            return results
            
        except Exception as e:
            logger.error(f"Error listando donaciones del donante {donante_id}: {e}")
            raise
    
    def obtener_por_donante(self, donante_id: int) -> List[Dict]:
        """Alias para listar_por_donante - compatibilidad con donante_app.py"""
        return self.listar_por_donante(donante_id)
    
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
    
    def listar_donaciones_por_campana(self, campana_id: int) -> List[Dict]:
        """
        Obtiene la lista completa de donaciones de una campaña específica.
        Incluye información del donante para mostrar en reportes.
        """
        try:
            query = """
            SELECT 
                d.Id_donacion,
                d.Id_donante,
                d.Id_campania,
                d.Tipo as TipoDonacion,
                d.Monto,
                d.Descripcion,
                d.FechaRegistro,
                d.Estado,
                don.Nombre as NombreDonante,
                don.Telefono as TelefonoDonante,
                don.Direccion as DireccionDonante
            FROM DONACION d
            LEFT JOIN DONANTE don ON d.Id_donante = don.Id_donante
            WHERE d.Id_campania = ?
            ORDER BY d.FechaRegistro DESC
            """
            
            results = self.db.execute_query(query, (campana_id,))
            
            donaciones = []
            for row in results:
                donaciones.append({
                    'Id_donacion': row.get('Id_donacion'),
                    'Id_donante': row.get('Id_donante'),
                    'Id_campania': row.get('Id_campania'),
                    'TipoDonacion': row.get('TipoDonacion', 'N/A'),
                    'Monto': float(row.get('Monto', 0)) if row.get('Monto') else 0.0,
                    'Descripcion': row.get('Descripcion', ''),
                    'FechaRegistro': row.get('FechaRegistro'),
                    'Estado': row.get('Estado'),
                    'NombreDonante': row.get('NombreDonante', 'Anónimo'),
                    'TelefonoDonante': row.get('TelefonoDonante', ''),
                    'DireccionDonante': row.get('DireccionDonante', '')
                })
            
            logger.info(f"Se listaron {len(donaciones)} donaciones para campaña #{campana_id}")
            return donaciones
            
        except Exception as e:
            logger.error(f"Error listando donaciones de campaña {campana_id}: {e}")
            return []
    
    def obtener_donaciones_con_transparencia(self) -> List[Dict]:
        """
        Obtiene todas las donaciones con información completa para reporte de transparencia
        """
        try:
            query = """
            SELECT 
                d.Id_donacion,
                d.Fecha as FechaDonacion,
                d.Tipo as TipoDonacion,
                d.Monto,
                d.Descripcion,
                d.Estado,
                d.Comprobante,
                don.Nombre as NombreDonante,
                don.Telefono as TelefonoDonante,
                c.Nombre as NombreCampania,
                c.Tipo as TipoCampania,
                c.Estado as EstadoCampania
            FROM DONACION d
            LEFT JOIN DONANTE don ON d.Id_donante = don.Id_donante
            LEFT JOIN CAMPANIA c ON d.Id_campania = c.Id_campania
            ORDER BY d.Fecha DESC, d.FechaRegistro DESC
            """
            
            results = self.db.execute_query(query)
            
            logger.info(f"Se obtuvieron {len(results)} donaciones para transparencia")
            return results
            
        except Exception as e:
            logger.error(f"Error obteniendo donaciones con transparencia: {e}")
            return []
    
    def actualizar_donacion(self, donacion_id: int, nuevo_monto: float, nuevo_estado: str = None):
        """
        Actualiza una donación existente
        ACTIVARÁ TRIGGER: trg_AuditarUpdateDonacion
        """
        try:
            connection = self.db.connect()
            cursor = connection.cursor()
            
            if nuevo_estado:
                query = """
                UPDATE DONACION 
                SET Monto = ?, Estado = ?
                WHERE Id_donacion = ?
                """
                cursor.execute(query, (nuevo_monto, nuevo_estado, donacion_id))
            else:
                query = """
                UPDATE DONACION 
                SET Monto = ?
                WHERE Id_donacion = ?
                """
                cursor.execute(query, (nuevo_monto, donacion_id))
            
            connection.commit()
            cursor.close()
            connection.close()
            
            logger.info(f"Donación {donacion_id} actualizada. Trigger de auditoría activado.")
            return True
            
        except Exception as e:
            logger.error(f"Error actualizando donación {donacion_id}: {e}")
            if connection:
                connection.rollback()
            raise Exception(f"No se pudo actualizar la donación: {e}")
    
    def eliminar_donacion(self, donacion_id: int):
        """
        Elimina una donación
        ACTIVARÁ TRIGGER: trg_AuditarDeleteDonacion
        """
        try:
            connection = self.db.connect()
            cursor = connection.cursor()
            
            # Eliminar la donación - esto activará el trigger de DELETE
            query = """
            DELETE FROM DONACION 
            WHERE Id_donacion = ?
            """
            cursor.execute(query, (donacion_id,))
            
            connection.commit()
            cursor.close()
            connection.close()
            
            logger.info(f"Donación {donacion_id} eliminada. Trigger de auditoría activado.")
            return True
            
        except Exception as e:
            logger.error(f"Error eliminando donación {donacion_id}: {e}")
            if connection:
                connection.rollback()
            raise Exception(f"No se pudo eliminar la donación: {e}")


# Instancia global del repositorio
donacion_repository = DonacionRepository()
