"""
Modelo de Donación - CAPA DE DOMINIO
Entidad principal del sistema
"""
from datetime import datetime, date
from typing import Optional


class Donacion:
    """Entidad Donación - Nueva estructura BD"""
    
    def __init__(
        self,
        donacion_id: Optional[int] = None,
        campana_id: int = None,
        donante_id: int = None,
        fecha: date = None,
        tipo: str = None,
        monto: Optional[float] = 0.0,
        descripcion: Optional[str] = None,
        comprobante: Optional[str] = None,
        metodo_pago: Optional[str] = None,
        estado: str = 'Recibida',
        fecha_registro: datetime = None,
        usuario_registro: Optional[str] = None,
        
        # Para compatibilidad con código antiguo
        bienes: Optional[list] = None
    ):
        self.donacion_id = donacion_id
        self.campana_id = campana_id
        self.donante_id = donante_id
        self.fecha = fecha or date.today()
        self.tipo = tipo or 'Efectivo'
        self.monto = monto or 0.0
        self.descripcion = descripcion
        self.comprobante = comprobante
        self.metodo_pago = metodo_pago
        self.estado = estado
        self.fecha_registro = fecha_registro or datetime.now()
        self.usuario_registro = usuario_registro
        self.bienes = bienes or []
        
        # Compatibilidad con código antiguo
        self.monto_efectivo = monto
        self.url_comprobante = comprobante
        self.estado_donacion = estado
        self.fecha_donacion = fecha_registro or datetime.now()
    
    def es_monetaria(self) -> bool:
        """Verifica si es donación monetaria"""
        return self.tipo == 'Efectivo' and self.monto > 0
    
    def es_especie(self) -> bool:
        """Verifica si es donación en especie"""
        return self.tipo in ['Víveres', 'Ropa', 'Medicinas', 'Equipos', 'Otros']
    
    def tiene_comprobante(self) -> bool:
        """Verifica si tiene comprobante digital"""
        return self.comprobante is not None and self.comprobante != ''
    
    def tiene_bienes(self) -> bool:
        """Verifica si tiene bienes asociados"""
        return len(self.bienes) > 0
    
    def to_dict(self) -> dict:
        """Convierte la entidad a diccionario"""
        return {
            'donacion_id': self.donacion_id,
            'donante_id': self.donante_id,
            'campana_id': self.campana_id,
            'tipo_donacion_id': self.tipo_donacion_id,
            'fecha_donacion': self.fecha_donacion.isoformat() if self.fecha_donacion else None,
            'monto_efectivo': self.monto_efectivo,
            'moneda': self.moneda,
            'metodo_recepcion': self.metodo_recepcion,
            'id_transaccion': self.id_transaccion,
            'url_comprobante': self.url_comprobante,
            'cantidad': self.cantidad,
            'unidad_medida': self.unidad_medida,
            'descripcion_detalle': self.descripcion_detalle,
            'id_envio_encomienda': self.id_envio_encomienda,
            'fecha_vencimiento': self.fecha_vencimiento.isoformat() if self.fecha_vencimiento else None,
            'estado_donacion': self.estado_donacion,
            'numero_recibo': self.numero_recibo,
            'observaciones': self.observaciones,
            'usuario_registro': self.usuario_registro
        }
    
    @staticmethod
    def from_dict(data: dict) -> 'Donacion':
        """Crea una instancia desde un diccionario"""
        return Donacion(
            donacion_id=data.get('DonacionID') or data.get('donacion_id'),
            donante_id=data.get('DonanteID') or data.get('donante_id'),
            campana_id=data.get('CampañaID') or data.get('campana_id'),
            tipo_donacion_id=data.get('TipoDonacionID') or data.get('tipo_donacion_id'),
            fecha_donacion=data.get('FechaDonacion') or data.get('fecha_donacion'),
            monto_efectivo=data.get('MontoEfectivo') or data.get('monto_efectivo'),
            moneda=data.get('Moneda') or data.get('moneda', 'PEN'),
            metodo_recepcion=data.get('MetodoRecepcion') or data.get('metodo_recepcion'),
            id_transaccion=data.get('ID_Transaccion') or data.get('id_transaccion'),
            url_comprobante=data.get('URL_Comprobante') or data.get('url_comprobante'),
            cantidad=data.get('Cantidad') or data.get('cantidad'),
            unidad_medida=data.get('UnidadMedida') or data.get('unidad_medida'),
            descripcion_detalle=data.get('DescripcionDetalle') or data.get('descripcion_detalle'),
            id_envio_encomienda=data.get('ID_EnvioEncomienda') or data.get('id_envio_encomienda'),
            fecha_vencimiento=data.get('FechaVencimiento') or data.get('fecha_vencimiento'),
            estado_donacion=data.get('EstadoDonacion') or data.get('estado_donacion', 'Recibida'),
            numero_recibo=data.get('NumeroRecibo') or data.get('numero_recibo'),
            observaciones=data.get('Observaciones') or data.get('observaciones'),
            usuario_registro=data.get('UsuarioRegistro') or data.get('usuario_registro')
        )
    
    def __repr__(self) -> str:
        if self.es_monetaria():
            return f"<Donacion {self.donacion_id}: {self.moneda} {self.monto_efectivo}>"
        else:
            return f"<Donacion {self.donacion_id}: {self.cantidad} {self.unidad_medida}>"
