"""
Repositorio de Donantes - CAPA DE INFRAESTRUCTURA
Acceso a datos de donantes usando SQL Server
"""
from typing import List, Dict, Optional
import logging

from app.infrastructure.database.connection import db

logger = logging.getLogger(__name__)


class DonanteRepository:
    """Repositorio para operaciones con Donantes"""
    
    def __init__(self):
        self.db = db
    
    def obtener_por_id(self, donante_id: int) -> Optional[Dict]:
        """
        Obtiene un donante por su ID
        
        Args:
            donante_id: ID del donante
            
        Returns:
            Diccionario con los datos del donante o None si no existe
        """
        try:
            query = """
            SELECT 
                Id_donante,
                Nombre,
                Tipo,
                DniRuc,
                Correo,
                Telefono,
                Direccion,
                Pais,
                EsRecurrente,
                Estado,
                FechaRegistro
            FROM DONANTE
            WHERE Id_donante = ?
            """
            
            result = self.db.execute_query(query, (donante_id,))
            
            if result and len(result) > 0:
                row = result[0]
                return {
                    'id': row['Id_donante'],
                    'nombre': row['Nombre'],
                    'apellido': '',
                    'nombre_completo': row['Nombre'],
                    'tipo_donante': row['Tipo'],
                    'tipo_documento': 'DNI/RUC',
                    'numero_documento': row['DniRuc'],
                    'email': row['Correo'],
                    'telefono': row['Telefono'],
                    'direccion': row['Direccion'],
                    'pais': row.get('Pais', 'Perú'),
                    'es_recurrente': row.get('EsRecurrente', False),
                    'fecha_registro': row['FechaRegistro'],
                    'activo': row['Estado']
                }
            
            return None
            
        except Exception as e:
            logger.error(f"Error obteniendo donante por ID: {str(e)}")
            raise
    
    def obtener_por_documento(self, numero_documento: str) -> Optional[Dict]:
        """
        Obtiene un donante por su número de documento
        
        Args:
            numero_documento: Número de documento del donante
            
        Returns:
            Diccionario con los datos del donante o None si no existe
        """
        try:
            query = """
            SELECT 
                Id_donante,
                Nombre,
                Tipo,
                DniRuc,
                Correo,
                Telefono,
                Direccion,
                Pais,
                EsRecurrente,
                Estado,
                FechaRegistro
            FROM DONANTE
            WHERE DniRuc = ?
            """
            
            result = self.db.execute_query(query, (numero_documento,))
            
            if result and len(result) > 0:
                row = result[0]  # Es un diccionario
                return {
                    'id': row['Id_donante'],
                    'nombre': row['Nombre'],
                    'apellido': '',
                    'nombre_completo': row['Nombre'],
                    'tipo_donante': row['Tipo'],
                    'tipo_documento': 'DNI/RUC',
                    'numero_documento': row['DniRuc'],
                    'email': row['Correo'],
                    'telefono': row['Telefono'],
                    'direccion': row['Direccion'],
                    'pais': row.get('Pais', 'Perú'),
                    'es_recurrente': row.get('EsRecurrente', False),
                    'fecha_registro': row['FechaRegistro'],
                    'activo': row['Estado']
                }
            
            return None
            
        except Exception as e:
            logger.error(f"Error obteniendo donante por documento: {str(e)}")
            raise
    
    def crear_donante(
        self,
        nombre: str,
        apellido: str = '',
        tipo_donante: str = 'Persona',
        tipo_documento: str = None,
        numero_documento: str = None,
        email: str = None,
        telefono: str = None,
        direccion: str = None
    ) -> int:
        """
        Crea un nuevo donante
        
        Args:
            nombre: Nombre del donante
            apellido: Apellido del donante (opcional)
            tipo_donante: 'Persona', 'Empresa' o 'Organización'
            tipo_documento: DNI, RUC, Pasaporte, CE
            numero_documento: Número del documento
            email: Correo electrónico
            telefono: Teléfono de contacto
            direccion: Dirección
            
        Returns:
            ID del donante creado
        """
        try:
            # Combinar nombre y apellido en un solo campo
            nombre_completo = f"{nombre} {apellido}".strip() if apellido else nombre
            
            # Mapear tipo_donante al formato correcto de la BD
            # Frontend envía: 'Persona', 'Empresa', 'Organización'
            # BD espera: 'Natural', 'Jurídica', 'Anónimo'
            tipo_map = {
                'Persona': 'Natural',
                'Empresa': 'Jurídica',
                'Organización': 'Jurídica',
                'Organizacion': 'Jurídica',
                'Anonimo': 'Anónimo',
                'Anónimo': 'Anónimo'
            }
            tipo_bd = tipo_map.get(tipo_donante, 'Natural')  # Por defecto Natural
            
            # Usar cursor para INSERT + SCOPE_IDENTITY
            cursor = self.db.get_cursor()
            
            cursor.execute("""
                INSERT INTO DONANTE (
                    Nombre,
                    Tipo,
                    DniRuc,
                    Correo,
                    Telefono,
                    Direccion,
                    Pais,
                    EsRecurrente,
                    Estado,
                    FechaRegistro
                ) VALUES (?, ?, ?, ?, ?, ?, 'Perú', 0, 1, GETDATE());
                
                SELECT CAST(SCOPE_IDENTITY() AS INT) AS Id_donante;
            """, (
                nombre_completo,
                tipo_bd,  # Usar el tipo mapeado
                numero_documento,
                email,
                telefono,
                direccion
            ))
            
            # Avanzar al siguiente resultset (el SELECT)
            if cursor.nextset():
                row = cursor.fetchone()
                if row:
                    donante_id = int(row[0])
                    self.db.connection.commit()
                    cursor.close()
                    logger.info(f"Donante creado exitosamente con ID: {donante_id}")
                    return donante_id
            
            self.db.connection.rollback()
            cursor.close()
            raise Exception("No se pudo obtener el ID del donante creado")
            
        except Exception as e:
            logger.error(f"Error creando donante: {str(e)}")
            raise
    
    def obtener_donaciones_donante(self, donante_id: int, limit: int = 100) -> List[Dict]:
        """
        Obtiene las donaciones de un donante específico
        
        INTEGRACIÓN: Incluye estadísticas usando funciones de BD:
        - fn_TotalDonadoPorDonante
        - fn_ContarDonacionesDonante
        
        Args:
            donante_id: ID del donante
            limit: Número máximo de donaciones a retornar
            
        Returns:
            Lista de diccionarios con las donaciones
        """
        try:
            query = f"""
            SELECT TOP {limit}
                d.Id_donacion,
                d.Fecha as FechaRegistro,
                d.Tipo,
                d.Monto,
                d.MetodoPago,
                d.Comprobante,
                d.Descripcion,
                d.Estado,
                c.Nombre as NombreCampania,
                dbo.fn_TotalDonadoPorDonante(d.Id_donante) AS TotalDonadoGeneral,
                dbo.fn_ContarDonacionesDonante(d.Id_donante) AS TotalDonacionesGeneral
            FROM DONACION d
            LEFT JOIN CAMPANIA c ON d.Id_campania = c.Id_campania
            WHERE d.Id_donante = ?
            ORDER BY d.Fecha DESC
            """
            
            result = self.db.execute_query(query, (donante_id,))
            
            donaciones = []
            total_general = None
            total_count = None
            
            for row in result:  # row es un diccionario
                # Guardar totales generales (son iguales en todas las filas)
                if total_general is None:
                    total_general = float(row.get('TotalDonadoGeneral', 0)) if row.get('TotalDonadoGeneral') else 0
                    total_count = int(row.get('TotalDonacionesGeneral', 0)) if row.get('TotalDonacionesGeneral') else 0
                
                donacion = {
                    'donacion_id': row['Id_donacion'],
                    'fecha_donacion': row['FechaRegistro'].isoformat() if row['FechaRegistro'] else None,
                    'tipo_donacion': row['Tipo'],
                    'categoria': 'Efectivo' if row['Tipo'] == 'Efectivo' else 'Especie',
                    'monto_efectivo': float(row['Monto']) if row['Monto'] else None,
                    'moneda': 'PEN',
                    'cantidad': None,
                    'unidad_medida': None,
                    'descripcion_detalle': row['Descripcion'],
                    'estado': row['Estado'],
                    'metodo_recepcion': row['MetodoPago'],
                    'campania': row['NombreCampania']
                }
                donaciones.append(donacion)
            
            logger.info(f"✓ Donaciones del donante {donante_id}: {len(donaciones)} (Total histórico: {total_count}, Monto: S/ {total_general:.2f})")
            return donaciones
            
        except Exception as e:
            logger.error(f"Error obteniendo donaciones del donante: {str(e)}")
            raise
