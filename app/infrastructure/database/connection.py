"""
Conexión a la base de datos SQL Server
CAPA DE INFRAESTRUCTURA - Database Connection
"""
import pyodbc
import logging
from typing import Optional
from config.settings import Config

logger = logging.getLogger(__name__)


class DatabaseConnection:
    """Clase para manejar la conexión a SQL Server"""
    
    def __init__(self):
        self.connection: Optional[pyodbc.Connection] = None
        self.config = Config.DB_CONFIG
    
    def connect(self) -> pyodbc.Connection:
        """Establece conexión con SQL Server"""
        try:
            connection_string = (
                f"DRIVER={{{self.config['driver']}}};"
                f"SERVER={self.config['server']};"
                f"DATABASE={self.config['database']};"
                f"UID={self.config['username']};"
                f"PWD={self.config['password']};"
                f"Encrypt=no;"
            )
            
            self.connection = pyodbc.connect(connection_string)
            logger.info(f"Conexión exitosa a {self.config['database']}")
            return self.connection
            
        except pyodbc.Error as e:
            logger.error(f"Error al conectar a la base de datos: {e}")
            raise Exception(f"No se pudo conectar a la base de datos: {e}")
    
    def disconnect(self):
        """Cierra la conexión a la base de datos"""
        if self.connection:
            self.connection.close()
            logger.info("Conexión cerrada")
    
    def get_cursor(self) -> pyodbc.Cursor:
        """Obtiene un cursor para ejecutar consultas"""
        if not self.connection:
            self.connect()
        return self.connection.cursor()
    
    def execute_query(self, query: str, params: tuple = None) -> list:
        """
        Ejecuta una consulta SELECT y retorna los resultados
        
        Args:
            query: Consulta SQL
            params: Parámetros de la consulta
            
        Returns:
            Lista de resultados
        """
        cursor = None
        try:
            # Usar conexión existente o crear nueva
            if not self.connection:
                self.connect()
            
            cursor = self.connection.cursor()
            
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            # Obtener nombres de columnas
            columns = [column[0] for column in cursor.description]
            
            # Convertir resultados a lista de diccionarios
            results = []
            for row in cursor.fetchall():
                results.append(dict(zip(columns, row)))
            
            return results
            
        except pyodbc.Error as e:
            logger.error(f"Error ejecutando consulta: {e}")
            # Intentar reconectar si la conexión está cerrada
            self.connection = None
            raise Exception(f"Error en la consulta: {e}")
        finally:
            if cursor:
                cursor.close()
    
    def execute_non_query(self, query: str, params: tuple = None) -> int:
        """
        Ejecuta una consulta INSERT, UPDATE o DELETE
        
        Args:
            query: Consulta SQL
            params: Parámetros de la consulta
            
        Returns:
            Número de filas afectadas
        """
        cursor = None
        try:
            # Usar conexión existente o crear nueva
            if not self.connection:
                self.connect()
            
            cursor = self.connection.cursor()
            
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            self.connection.commit()
            affected_rows = cursor.rowcount
            
            return affected_rows
            
        except pyodbc.Error as e:
            if self.connection:
                self.connection.rollback()
            logger.error(f"Error ejecutando operación: {e}")
            # Intentar reconectar si la conexión está cerrada
            self.connection = None
            raise Exception(f"Error en la operación: {e}")
        finally:
            if cursor:
                cursor.close()
    
    def execute_procedure(self, procedure_name: str, params: dict = None) -> dict:
        """
        Ejecuta un procedimiento almacenado
        
        Args:
            procedure_name: Nombre del procedimiento
            params: Diccionario con parámetros del procedimiento
            
        Returns:
            Diccionario con resultados y parámetros de salida
        """
        try:
            cursor = self.get_cursor()
            
            # Construir llamada al procedimiento
            if params:
                param_placeholders = ', '.join(['?' for _ in params.values()])
                call_stmt = f"{{CALL {procedure_name}({param_placeholders})}}"
                cursor.execute(call_stmt, list(params.values()))
            else:
                call_stmt = f"{{CALL {procedure_name}()}}"
                cursor.execute(call_stmt)
            
            # Obtener resultados si los hay
            results = []
            try:
                columns = [column[0] for column in cursor.description]
                for row in cursor.fetchall():
                    results.append(dict(zip(columns, row)))
            except:
                pass  # El procedimiento no retorna resultados
            
            self.connection.commit()
            cursor.close()
            
            return {
                'success': True,
                'results': results
            }
            
        except pyodbc.Error as e:
            self.connection.rollback()
            logger.error(f"Error ejecutando procedimiento {procedure_name}: {e}")
            raise Exception(f"Error en el procedimiento: {e}")
    
    def __enter__(self):
        """Context manager - entrada"""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager - salida"""
        self.disconnect()


# Instancia global de la conexión
db = DatabaseConnection()
