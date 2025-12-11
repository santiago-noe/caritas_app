"""
Repositorio de Tipos de Donación - CAPA DE INFRAESTRUCTURA
Acceso a datos de tipos de donación usando SQL Server
"""
from typing import List, Dict
import logging

from app.infrastructure.database.connection import db

logger = logging.getLogger(__name__)


class TipoDonacionRepository:
    """Repositorio para operaciones con TiposDonacion"""
    
    def __init__(self):
        self.db = db
    
    def obtener_todos(self) -> List[Dict]:
        """
        Obtiene todos los tipos de donación disponibles
        
        Returns:
            Lista de diccionarios con los tipos de donación
        """
        try:
            query = """
            SELECT 
                TipoDonacionID,
                Nombre,
                Descripcion,
                Categoria,
                UnidadMedida,
                RequiereDetalle
            FROM TiposDonacion
            WHERE Activo = 1
            ORDER BY Categoria, Nombre
            """
            
            result = self.db.execute_query(query)
            
            # result ya es una lista de diccionarios gracias a execute_query
            tipos = []
            for row in result:
                tipos.append({
                    'tipo_donacion_id': row['TipoDonacionID'],
                    'nombre': row['Nombre'],
                    'descripcion': row['Descripcion'],
                    'categoria': row['Categoria'],
                    'unidad_medida': row['UnidadMedida'],
                    'requiere_detalle': row['RequiereDetalle']
                })
            
            logger.info(f"Se obtuvieron {len(tipos)} tipos de donación")
            return tipos
            
        except Exception as e:
            logger.error(f"Error obteniendo tipos de donación: {str(e)}")
            raise
    
    def obtener_por_categoria(self, categoria: str) -> List[Dict]:
        """
        Obtiene tipos de donación filtrados por categoría
        
        Args:
            categoria: 'Monetaria' o 'Especie'
            
        Returns:
            Lista de diccionarios con los tipos de donación
        """
        try:
            query = """
            SELECT 
                TipoDonacionID,
                Nombre,
                Descripcion,
                Categoria,
                UnidadMedida,
                RequiereDetalle
            FROM TiposDonacion
            WHERE Activo = 1 AND Categoria = ?
            ORDER BY Nombre
            """
            
            result = self.db.execute_query(query, (categoria,))
            
            # result ya es una lista de diccionarios
            tipos = []
            for row in result:
                tipos.append({
                    'tipo_donacion_id': row['TipoDonacionID'],
                    'nombre': row['Nombre'],
                    'descripcion': row['Descripcion'],
                    'categoria': row['Categoria'],
                    'unidad_medida': row['UnidadMedida'],
                    'requiere_detalle': row['RequiereDetalle']
                })
            
            logger.info(f"Se obtuvieron {len(tipos)} tipos de donación de categoría '{categoria}'")
            return tipos
            
        except Exception as e:
            logger.error(f"Error obteniendo tipos de donación por categoría: {str(e)}")
            raise
    
    def obtener_por_id(self, tipo_id: int) -> Dict:
        """
        Obtiene un tipo de donación por su ID
        
        Args:
            tipo_id: ID del tipo de donación
            
        Returns:
            Diccionario con los datos del tipo de donación
        """
        try:
            query = """
            SELECT 
                TipoDonacionID,
                Nombre,
                Descripcion,
                Categoria,
                UnidadMedida,
                RequiereDetalle
            FROM TiposDonacion
            WHERE TipoDonacionID = ? AND Activo = 1
            """
            
            result = self.db.execute_query(query, (tipo_id,))
            
            if result and len(result) > 0:
                row = result[0]  # Primer resultado (es un diccionario)
                return {
                    'tipo_donacion_id': row['TipoDonacionID'],
                    'nombre': row['Nombre'],
                    'descripcion': row['Descripcion'],
                    'categoria': row['Categoria'],
                    'unidad_medida': row['UnidadMedida'],
                    'requiere_detalle': row['RequiereDetalle']
                }
            
            return None
            
        except Exception as e:
            logger.error(f"Error obteniendo tipo de donación por ID: {str(e)}")
            raise
