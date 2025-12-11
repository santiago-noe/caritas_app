"""
Caso de Uso: Listar Donaciones
CAPA DE APLICACIÓN
"""
import logging
from typing import List, Optional, Dict

from app.infrastructure.repositories.donacion_repository_new import DonacionRepository
from app.domain.models.donacion import Donacion

logger = logging.getLogger(__name__)


class ListarDonacionesUseCase:
    """Caso de uso para listar y consultar donaciones"""
    
    def __init__(self):
        self.donacion_repo = DonacionRepository()
    
    def ejecutar(self, limite: int = 100) -> List[Donacion]:
        """
        Lista todas las donaciones
        
        Args:
            limite: Número máximo de resultados
            
        Returns:
            Lista de donaciones
        """
        try:
            logger.info(f"Listando donaciones (límite: {limite})")
            donaciones = self.donacion_repo.listar_todas(limite=limite)
            logger.info(f"Se encontraron {len(donaciones)} donaciones")
            return donaciones
        except Exception as e:
            logger.error(f"Error listando donaciones: {e}")
            # Retornar lista vacía en lugar de lanzar excepción
            return []
    
    def obtener_por_id(self, donacion_id: int) -> Optional[Donacion]:
        """
        Obtiene una donación por su ID
        
        Args:
            donacion_id: ID de la donación
            
        Returns:
            Donación encontrada o None
        """
        try:
            logger.info(f"Obteniendo donación {donacion_id}")
            return self.donacion_repo.obtener_por_id(donacion_id)
        except Exception as e:
            logger.error(f"Error obteniendo donación {donacion_id}: {e}")
            raise Exception(f"No se pudo obtener la donación: {str(e)}")
    
    def listar_por_donante(self, donante_id: int) -> List[Donacion]:
        """
        Lista donaciones de un donante específico
        
        Args:
            donante_id: ID del donante
            
        Returns:
            Lista de donaciones del donante
        """
        try:
            logger.info(f"Listando donaciones del donante {donante_id}")
            return self.donacion_repo.listar_por_donante(donante_id)
        except Exception as e:
            logger.error(f"Error listando donaciones del donante {donante_id}: {e}")
            raise Exception(f"No se pudieron listar las donaciones: {str(e)}")
    
    def listar_por_campana(self, campana_id: int) -> List[Donacion]:
        """
        Lista donaciones de una campaña específica
        
        Args:
            campana_id: ID de la campaña
            
        Returns:
            Lista de donaciones de la campaña
        """
        try:
            logger.info(f"Listando donaciones de la campaña {campana_id}")
            return self.donacion_repo.listar_por_campana(campana_id)
        except Exception as e:
            logger.error(f"Error listando donaciones de la campaña {campana_id}: {e}")
            raise Exception(f"No se pudieron listar las donaciones: {str(e)}")
    
    def obtener_con_transparencia(self) -> List[Dict]:
        """
        Obtiene donaciones monetarias con información de transparencia
        (Yape, Plin, Transferencias con URLs de comprobantes)
        
        Returns:
            Lista de donaciones con transparencia
        """
        try:
            logger.info("Obteniendo donaciones con transparencia")
            return self.donacion_repo.obtener_donaciones_con_transparencia()
        except Exception as e:
            logger.error(f"Error obteniendo transparencia: {e}")
            raise Exception(f"No se pudo obtener la información de transparencia: {str(e)}")
    
    def obtener_inventario(self) -> List[Dict]:
        """
        Obtiene el inventario de donaciones en especie disponibles
        
        Returns:
            Lista de inventario disponible
        """
        try:
            logger.info("Obteniendo inventario disponible")
            return self.donacion_repo.obtener_inventario_disponible()
        except Exception as e:
            logger.error(f"Error obteniendo inventario: {e}")
            raise Exception(f"No se pudo obtener el inventario: {str(e)}")
