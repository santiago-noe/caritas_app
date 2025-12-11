"""
Caso de Uso: Registrar Donación en Especie
CAPA DE APLICACIÓN
"""
import logging
from datetime import date
from typing import Optional

from app.infrastructure.repositories.donacion_repository import DonacionRepository

logger = logging.getLogger(__name__)


class RegistrarDonacionEspecieUseCase:
    """Caso de uso para registrar donaciones en especie (alimentos, ropa, etc.)"""
    
    def __init__(self):
        self.donacion_repo = DonacionRepository()
    
    def ejecutar(
        self,
        donante_id: int,
        campana_id: int,
        almacen_id: int,
        tipo: str,
        bienes: list,
        descripcion: Optional[str] = None,
        usuario_registro: Optional[str] = None
    ) -> int:
        """
        Registra una donación en especie con sus bienes asociados
        
        Args:
            donante_id: ID del donante
            campana_id: ID de la campaña (OBLIGATORIO)
            almacen_id: ID del almacén donde se guardarán los bienes
            tipo: Tipo de donación (Víveres, Ropa, Medicinas, Equipos, Otros)
            bienes: Lista de bienes [{categoria, nombre, cantidad, unidad_medida, valor_estimado, fecha_vencimiento}]
            descripcion: Descripción general
            usuario_registro: Usuario que registra
            
        Returns:
            ID de la donación creada
            
        Raises:
            ValueError: Si los datos son inválidos
            Exception: Si hay error en la base de datos
        """
        try:
            # Validaciones de negocio
            if not campana_id:
                raise ValueError("La campaña es obligatoria")
            
            if not almacen_id:
                raise ValueError("El almacén es obligatorio")
            
            if not bienes or len(bienes) == 0:
                raise ValueError("Debe especificar al menos un bien")
            
            if tipo not in ['Víveres', 'Ropa', 'Medicinas', 'Equipos', 'Otros']:
                raise ValueError(f"Tipo de donación inválido: {tipo}")
            
            # Validar cada bien
            for bien in bienes:
                if not bien.get('nombre') or not bien.get('cantidad') or bien.get('cantidad') <= 0:
                    raise ValueError("Cada bien debe tener nombre y cantidad válida")
            
            # Registrar donación
            logger.info(f"Registrando donación en especie: {len(bienes)} bienes de donante {donante_id}")
            
            donacion_id = self.donacion_repo.crear_donacion_especie(
                donante_id=donante_id,
                campana_id=campana_id,
                almacen_id=almacen_id,
                tipo=tipo,
                bienes=bienes,
                descripcion=descripcion,
                usuario_registro=usuario_registro
            )
            
            logger.info(f"Donación en especie registrada con ID: {donacion_id}")
            
            return donacion_id
            
        except ValueError as e:
            logger.error(f"Error de validación: {e}")
            raise
        except Exception as e:
            logger.error(f"Error registrando donación en especie: {e}")
            raise Exception(f"No se pudo registrar la donación: {str(e)}")
