"""
Caso de Uso: Registrar Donación Monetaria
CAPA DE APLICACIÓN
"""
import logging
from typing import Optional

from app.infrastructure.repositories.donacion_repository import DonacionRepository

logger = logging.getLogger(__name__)


class RegistrarDonacionMonetariaUseCase:
    """Caso de uso para registrar donaciones monetarias (Yape, Plin, Transferencias)"""
    
    def __init__(self):
        self.donacion_repo = DonacionRepository()
    
    def ejecutar(
        self,
        donante_id: int,
        campana_id: int,
        monto: float,
        metodo_pago: Optional[str] = None,
        comprobante: Optional[str] = None,
        descripcion: Optional[str] = None,
        usuario_registro: Optional[str] = None
    ) -> int:
        """
        Registra una donación monetaria con transparencia
        
        Args:
            donante_id: ID del donante
            campana_id: ID de la campaña (OBLIGATORIO en nueva BD)
            monto: Monto donado
            metodo_pago: Yape, Plin, Transferencia, etc.
            comprobante: URL o ruta del comprobante digital
            descripcion: Descripción adicional
            usuario_registro: Usuario que registra
            
        Returns:
            ID de la donación creada
            
        Raises:
            ValueError: Si los datos son inválidos
            Exception: Si hay error en la base de datos
        """
        try:
            # Validaciones de negocio
            if monto <= 0:
                raise ValueError("El monto debe ser mayor a cero")
            
            if not campana_id:
                raise ValueError("La campaña es obligatoria en la nueva estructura")
            
            # Validar método de pago si se proporciona
            metodos_validos = ['Yape', 'Plin', 'Transferencia Bancaria', 'Internacional', 'Efectivo', 'Tarjeta']
            if metodo_pago and metodo_pago not in metodos_validos:
                logger.warning(f"Método de pago no estándar: {metodo_pago}")
            
            # Registrar donación
            logger.info(f"Registrando donación monetaria: PEN {monto} de donante {donante_id} para campaña {campana_id}")
            
            donacion_id = self.donacion_repo.crear_donacion_monetaria(
                donante_id=donante_id,
                campana_id=campana_id,
                monto=monto,
                metodo_pago=metodo_pago,
                comprobante=comprobante,
                descripcion=descripcion,
                usuario_registro=usuario_registro
            )
            
            logger.info(f"Donación monetaria registrada con ID: {donacion_id}")
            
            return donacion_id
            
        except ValueError as e:
            logger.error(f"Error de validación: {e}")
            raise
        except Exception as e:
            logger.error(f"Error registrando donación monetaria: {e}")
            raise Exception(f"No se pudo registrar la donación: {str(e)}")
