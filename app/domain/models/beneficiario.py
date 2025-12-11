"""
Modelo de Beneficiario - CAPA DE DOMINIO
"""
from datetime import datetime, date
from typing import Optional


class Beneficiario:
    """Entidad Beneficiario"""
    
    def __init__(
        self,
        beneficiario_id: Optional[int] = None,
        tipo_documento: str = 'DNI',
        numero_documento: Optional[str] = None,
        nombre: str = None,
        apellido: str = None,
        fecha_nacimiento: Optional[date] = None,
        genero: Optional[str] = None,
        telefono: Optional[str] = None,
        email: Optional[str] = None,
        
        # Ubicación
        direccion: str = None,
        distrito: Optional[str] = None,
        provincia: Optional[str] = None,
        departamento: Optional[str] = None,
        
        # Información socioeconómica
        numero_miembros_familia: int = 1,
        condicion_economica: Optional[str] = None,
        situacion_especial: Optional[str] = None,
        observaciones: Optional[str] = None,
        
        # Control
        fecha_registro: datetime = None,
        activo: bool = True
    ):
        self.beneficiario_id = beneficiario_id
        self.tipo_documento = tipo_documento
        self.numero_documento = numero_documento
        self.nombre = nombre
        self.apellido = apellido
        self.fecha_nacimiento = fecha_nacimiento
        self.genero = genero
        self.telefono = telefono
        self.email = email
        
        self.direccion = direccion
        self.distrito = distrito
        self.provincia = provincia
        self.departamento = departamento
        
        self.numero_miembros_familia = numero_miembros_familia
        self.condicion_economica = condicion_economica
        self.situacion_especial = situacion_especial
        self.observaciones = observaciones
        
        self.fecha_registro = fecha_registro or datetime.now()
        self.activo = activo
    
    def nombre_completo(self) -> str:
        """Retorna el nombre completo"""
        return f"{self.nombre} {self.apellido}"
    
    def to_dict(self) -> dict:
        """Convierte la entidad a diccionario"""
        return {
            'beneficiario_id': self.beneficiario_id,
            'tipo_documento': self.tipo_documento,
            'numero_documento': self.numero_documento,
            'nombre': self.nombre,
            'apellido': self.apellido,
            'fecha_nacimiento': self.fecha_nacimiento.isoformat() if self.fecha_nacimiento else None,
            'genero': self.genero,
            'telefono': self.telefono,
            'email': self.email,
            'direccion': self.direccion,
            'distrito': self.distrito,
            'provincia': self.provincia,
            'departamento': self.departamento,
            'numero_miembros_familia': self.numero_miembros_familia,
            'condicion_economica': self.condicion_economica,
            'situacion_especial': self.situacion_especial,
            'observaciones': self.observaciones,
            'fecha_registro': self.fecha_registro.isoformat() if self.fecha_registro else None,
            'activo': self.activo
        }
    
    @staticmethod
    def from_dict(data: dict) -> 'Beneficiario':
        """Crea una instancia desde un diccionario"""
        return Beneficiario(
            beneficiario_id=data.get('BeneficiarioID') or data.get('beneficiario_id'),
            tipo_documento=data.get('TipoDocumento') or data.get('tipo_documento', 'DNI'),
            numero_documento=data.get('NumeroDocumento') or data.get('numero_documento'),
            nombre=data.get('Nombre') or data.get('nombre'),
            apellido=data.get('Apellido') or data.get('apellido'),
            fecha_nacimiento=data.get('FechaNacimiento') or data.get('fecha_nacimiento'),
            genero=data.get('Genero') or data.get('genero'),
            telefono=data.get('Telefono') or data.get('telefono'),
            email=data.get('Email') or data.get('email'),
            direccion=data.get('Direccion') or data.get('direccion'),
            distrito=data.get('Distrito') or data.get('distrito'),
            provincia=data.get('Provincia') or data.get('provincia'),
            departamento=data.get('Departamento') or data.get('departamento'),
            numero_miembros_familia=data.get('NumeroMiembrosFamilia') or data.get('numero_miembros_familia', 1),
            condicion_economica=data.get('CondicionEconomica') or data.get('condicion_economica'),
            situacion_especial=data.get('SituacionEspecial') or data.get('situacion_especial'),
            observaciones=data.get('Observaciones') or data.get('observaciones'),
            fecha_registro=data.get('FechaRegistro') or data.get('fecha_registro'),
            activo=data.get('Activo') or data.get('activo', True)
        )
    
    def __repr__(self) -> str:
        return f"<Beneficiario {self.beneficiario_id}: {self.nombre_completo()}>"
