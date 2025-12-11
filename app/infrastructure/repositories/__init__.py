# Paquete de repositorios

from app.infrastructure.repositories.donacion_repository import DonacionRepository, donacion_repository
from app.infrastructure.repositories.campania_repository import CampaniaRepository, campania_repository

__all__ = [
    'DonacionRepository',
    'donacion_repository',
    'CampaniaRepository',
    'campania_repository'
]
