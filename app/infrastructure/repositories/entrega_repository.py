import logging
from typing import List, Dict, Optional
from app.infrastructure.database.connection import DatabaseConnection

logger = logging.getLogger(__name__)

class EntregaRepository:
    def __init__(self):
        self.db = DatabaseConnection()
    
    def listar_todas(self, limite=100):
        try:
            connection = self.db.connect()
            cursor = connection.cursor()
            
            query = """
            SELECT 
                d.Id_distribucion,
                d.Id_beneficiario,
                d.Fecha,
                d.Estado,
                d.Responsable,
                d.LugarEntrega,
                d.Observacion,
                b.NombreCompleto as BeneficiarioNombre,
                b.DniRuc as BeneficiarioDNI
            FROM DISTRIBUCION d
            INNER JOIN BENEFICIARIO b ON d.Id_beneficiario = b.Id_beneficiario
            ORDER BY d.Fecha DESC
            """
            
            cursor.execute(query)
            
            entregas = []
            for row in cursor.fetchall():
                entregas.append({
                    'id': row.Id_distribucion,
                    'beneficiario_id': row.Id_beneficiario,
                    'fecha_entrega': row.Fecha,
                    'estado': row.Estado or '',
                    'responsable': row.Responsable or '',
                    'lugar_entrega': row.LugarEntrega or '',
                    'observaciones': row.Observacion or '',
                    'beneficiario_nombre': row.BeneficiarioNombre or '',
                    'beneficiario_dni': row.BeneficiarioDNI or ''
                })
            
            cursor.close()
            connection.close()
            logger.info(f"Se listaron {len(entregas)} entregas")
            return entregas
        except Exception as e:
            logger.error(f"Error: {e}")
            raise Exception(f"No se pudieron listar entregas: {e}")
    
    def obtener_por_id(self, entrega_id):
        try:
            connection = self.db.connect()
            cursor = connection.cursor()
            
            query = """
            SELECT 
                d.Id_distribucion,
                d.Id_beneficiario,
                d.Fecha,
                d.Estado,
                d.Responsable,
                d.LugarEntrega,
                d.Observacion,
                d.FechaRegistro,
                d.UsuarioRegistro,
                b.NombreCompleto as BeneficiarioNombre,
                b.DniRuc as BeneficiarioDNI
            FROM DISTRIBUCION d
            INNER JOIN BENEFICIARIO b ON d.Id_beneficiario = b.Id_beneficiario
            WHERE d.Id_distribucion = ?
            """
            
            cursor.execute(query, (entrega_id,))
            row = cursor.fetchone()
            
            if row:
                entrega = {
                    'id': row.Id_distribucion,
                    'beneficiario_id': row.Id_beneficiario,
                    'fecha_entrega': row.Fecha,
                    'estado': row.Estado or '',
                    'responsable': row.Responsable or '',
                    'lugar_entrega': row.LugarEntrega or '',
                    'observaciones': row.Observacion or '',
                    'fecha_registro': row.FechaRegistro,
                    'usuario_registro': row.UsuarioRegistro or '',
                    'beneficiario_nombre': row.BeneficiarioNombre or '',
                    'beneficiario_dni': row.BeneficiarioDNI or ''
                }
                cursor.close()
                connection.close()
                return entrega
            else:
                cursor.close()
                connection.close()
                return None
        except Exception as e:
            logger.error(f"Error: {e}")
            raise Exception(f"No se pudo obtener entrega: {e}")
    
    def obtener_detalles_entrega(self, entrega_id):
        try:
            connection = self.db.connect()
            cursor = connection.cursor()
            
            query = """
            SELECT 
                dd.Id_detalle,
                dd.Id_bien,
                dd.Cantidad,
                b.Nombre,
                b.UnidadMedida,
                b.Categoria
            FROM DETALLE_DISTRIBUCION dd
            INNER JOIN BIEN b ON dd.Id_bien = b.Id_bien
            WHERE dd.Id_distribucion = ?
            """
            
            cursor.execute(query, (entrega_id,))
            
            detalles = []
            for row in cursor.fetchall():
                detalles.append({
                    'id': row.Id_detalle,
                    'bien_id': row.Id_bien,
                    'cantidad': int(row.Cantidad) if row.Cantidad else 0,
                    'descripcion': row.Nombre or 'Sin descripción',
                    'nombre': row.Nombre or '',
                    'unidad': row.UnidadMedida or 'Unidad',
                    'categoria': row.Categoria or ''
                })
            
            cursor.close()
            connection.close()
            return detalles
        except Exception as e:
            logger.error(f"Error: {e}")
            raise Exception(f"No se pudieron obtener detalles: {e}")
    
    def crear_entrega(self, beneficiario_id: int, campana_id: int = None, fecha: str = None, 
                     responsable: str = 'Admin Web', lugar_entrega: str = '', estado: str = 'Planificada',
                     observaciones: str = '', bienes: List[Dict] = None):
        """
        Crea una nueva distribución completa con uno o más bienes.
        
        Args:
            beneficiario_id: ID del beneficiario
            campana_id: ID de la campaña (opcional)
            fecha: Fecha de entrega (formato YYYY-MM-DD, si es None usa fecha actual)
            responsable: Nombre del responsable
            lugar_entrega: Lugar donde se realizará la entrega
            estado: Estado de la distribución (Planificada, En Proceso, Completada, Cancelada)
            observaciones: Observaciones adicionales
            bienes: Lista de dict con {'bien_id': int, 'cantidad': float}
        
        Returns:
            ID de la distribución creada
        """
        connection = None
        cursor = None
        try:
            connection = self.db.connect()
            cursor = connection.cursor()
            
            # Fecha por defecto: hoy
            if not fecha:
                fecha_sql = "CAST(GETDATE() AS DATE)"
                fecha_param = None
            else:
                fecha_sql = "?"
                fecha_param = fecha
            
            # 1. Crear el encabezado de la distribución
            # NOTA: No podemos usar OUTPUT sin INTO porque hay triggers en DISTRIBUCION
            query_distribucion = f"""
            INSERT INTO DISTRIBUCION (
                Id_campania,
                Id_beneficiario, 
                Fecha, 
                Responsable,
                LugarEntrega,
                Estado,
                Observacion,
                FechaRegistro,
                UsuarioRegistro
            )
            VALUES (?, ?, {fecha_sql}, ?, ?, ?, ?, GETDATE(), SYSTEM_USER);
            
            SELECT CAST(SCOPE_IDENTITY() AS INT) AS Id_distribucion;
            """
            
            params = [campana_id, beneficiario_id]
            if fecha_param:
                params.append(fecha_param)
            params.extend([responsable, lugar_entrega, estado, observaciones])
            
            cursor.execute(query_distribucion, tuple(params))
            
            # Obtener el ID de la distribución recién creada
            # Avanzar al conjunto de resultados del SELECT
            distribucion_id = None
            while True:
                try:
                    row = cursor.fetchone()
                    if row and row[0]:
                        distribucion_id = int(row[0])
                        break
                    # Intentar avanzar al siguiente conjunto de resultados
                    if not cursor.nextset():
                        break
                except Exception as e:
                    logger.debug(f"Avanzando conjuntos de resultados: {e}")
                    try:
                        if not cursor.nextset():
                            break
                    except:
                        break
            
            if not distribucion_id:
                raise Exception("No se pudo obtener el ID de la distribución creada. Verifica que la tabla DISTRIBUCION tenga IDENTITY.")
            
            logger.info(f"Distribución creada con ID: {distribucion_id}")
            
            # 2. Crear los detalles si se proporcionaron bienes
            if bienes and len(bienes) > 0:
                query_detalle = """
                INSERT INTO DETALLE_DISTRIBUCION (
                    Id_distribucion,
                    Id_bien,
                    Cantidad,
                    FechaRegistro
                )
                VALUES (?, ?, ?, GETDATE())
                """
                
                for bien in bienes:
                    logger.info(f"Insertando bien {bien.get('bien_id')} con cantidad {bien.get('cantidad', 1)} para distribución {distribucion_id}")
                    cursor.execute(query_detalle, (
                        distribucion_id, 
                        bien.get('bien_id'), 
                        bien.get('cantidad', 1)
                    ))
                
                logger.info(f"Distribución #{distribucion_id} creada con {len(bienes)} bienes")
            else:
                logger.info(f"Distribución #{distribucion_id} creada sin bienes (solo encabezado)")
            
            # Commit de toda la transacción (encabezado + detalles)
            connection.commit()
            
            cursor.close()
            connection.close()
            
            return int(distribucion_id)
            
        except Exception as e:
            # Hacer rollback en caso de error
            if connection:
                try:
                    connection.rollback()
                    logger.info("Rollback realizado exitosamente")
                except:
                    pass
            
            if cursor:
                try:
                    cursor.close()
                except:
                    pass
            
            if connection:
                try:
                    connection.close()
                except:
                    pass
            
            logger.error(f"Error al crear distribución: {e}")
            raise Exception(f"No se pudo crear la distribución: {e}")
    
    def crear_entrega_monetaria(self, beneficiario_id: int, campana_id: int, monto: float,
                               concepto: str, responsable: str = 'Admin Web',
                               lugar_entrega: str = '', observaciones: str = ''):
        """
        Crea una nueva distribución de tipo monetaria.
        
        Args:
            beneficiario_id: ID del beneficiario
            campana_id: ID de la campaña
            monto: Monto monetario a entregar
            concepto: Concepto o descripción de la entrega monetaria
            responsable: Nombre del responsable
            lugar_entrega: Lugar donde se realizará la entrega
            observaciones: Observaciones adicionales
        
        Returns:
            ID de la distribución creada
        """
        try:
            connection = self.db.connect()
            cursor = connection.cursor()
            
            # Crear distribución monetaria
            query = """
            INSERT INTO DISTRIBUCION (
                Id_campania,
                Id_beneficiario,
                Fecha,
                Responsable,
                LugarEntrega,
                Observacion,
                Estado,
                TipoEntrega,
                MontoMonetario,
                ConceptoMonetario,
                FechaRegistro,
                UsuarioRegistro
            )
            VALUES (?, ?, CAST(GETDATE() AS DATE), ?, ?, ?, 'Completada', 'Monetaria', ?, ?, GETDATE(), SYSTEM_USER)
            """
            
            cursor.execute(query, (
                campana_id,
                beneficiario_id,
                responsable,
                lugar_entrega,
                observaciones,
                monto,
                concepto
            ))
            
            connection.commit()
            
            # Obtener el ID de la distribución recién creada
            cursor.execute("SELECT @@IDENTITY")
            distribucion_id = cursor.fetchone()[0]
            
            logger.info(f"Entrega monetaria #{distribucion_id} creada: ${monto} - {concepto}")
            
            cursor.close()
            connection.close()
            
            return int(distribucion_id)
            
        except Exception as e:
            logger.error(f"Error al crear entrega monetaria: {e}")
            raise Exception(f"No se pudo crear la entrega monetaria: {e}")

