import logging
from typing import List, Dict, Optional
from app.infrastructure.database.connection import DatabaseConnection

logger = logging.getLogger(__name__)

class BeneficiarioRepository:
    def __init__(self):
        self.db = DatabaseConnection()
    
    def listar_todos(self, limite=100):
        try:
            connection = self.db.connect()
            cursor = connection.cursor()
            
            query = "SELECT TOP (?) Id_beneficiario, Tipo, DniRuc, NombreCompleto, FechaNacimiento, Genero, Telefono, Direccion, Distrito, Provincia, Region, NumFamiliares, CondicionVulnerabilidad, Estado, FechaRegistro FROM BENEFICIARIO WHERE Estado = 1 ORDER BY FechaRegistro DESC"
            
            cursor.execute(query, (limite,))
            
            beneficiarios = []
            for row in cursor.fetchall():
                beneficiarios.append({
                    'id': row.Id_beneficiario,
                    'tipo': row.Tipo or 'Persona',
                    'numero_documento': row.DniRuc or '',
                    'nombre': row.NombreCompleto or '',
                    'apellido': '',  # En nueva BD solo hay NombreCompleto
                    'fecha_nacimiento': row.FechaNacimiento.strftime('%Y-%m-%d') if row.FechaNacimiento else '',
                    'genero': row.Genero or '',
                    'telefono': row.Telefono or '',
                    'direccion': row.Direccion or '',
                    'distrito': row.Distrito or '',
                    'provincia': row.Provincia or '',
                    'departamento': row.Region or '',
                    'numero_miembros_familia': row.NumFamiliares or 1,
                    'condicion_economica': row.CondicionVulnerabilidad or '',
                    'situacion_especial': '',
                    'observaciones': '',
                    'fecha_registro': row.FechaRegistro.strftime('%Y-%m-%d %H:%M:%S') if row.FechaRegistro else '',
                    'activo': row.Estado
                })
            
            cursor.close()
            connection.close()
            logger.info(f"Se listaron {len(beneficiarios)} beneficiarios")
            return beneficiarios
        except Exception as e:
            logger.error(f"Error: {e}")
            raise Exception(f"No se pudieron listar: {e}")
    
    def obtener_por_id(self, beneficiario_id):
        try:
            connection = self.db.connect()
            cursor = connection.cursor()
            query = "SELECT Id_beneficiario, Tipo, DniRuc, NombreCompleto, FechaNacimiento, Genero, Telefono, Direccion, Distrito, Provincia, Region, NumFamiliares, CondicionVulnerabilidad, Estado, FechaRegistro FROM BENEFICIARIO WHERE Id_beneficiario = ?"
            cursor.execute(query, (beneficiario_id,))
            row = cursor.fetchone()
            if row:
                beneficiario = {
                    'id': row.Id_beneficiario,
                    'tipo': row.Tipo or 'Persona',
                    'numero_documento': row.DniRuc or '',
                    'nombre': row.NombreCompleto or '',
                    'apellido': '',
                    'fecha_nacimiento': row.FechaNacimiento.strftime('%Y-%m-%d') if row.FechaNacimiento else '',
                    'genero': row.Genero or '',
                    'telefono': row.Telefono or '',
                    'direccion': row.Direccion or '',
                    'distrito': row.Distrito or '',
                    'provincia': row.Provincia or '',
                    'departamento': row.Region or '',
                    'numero_miembros_familia': row.NumFamiliares or 1,
                    'condicion_economica': row.CondicionVulnerabilidad or '',
                    'situacion_especial': '',
                    'observaciones': '',
                    'fecha_registro': row.FechaRegistro.strftime('%Y-%m-%d %H:%M:%S') if row.FechaRegistro else '',
                    'activo': row.Estado
                }
                cursor.close()
                connection.close()
                return beneficiario
            else:
                cursor.close()
                connection.close()
                return None
        except Exception as e:
            logger.error(f"Error: {e}")
            raise Exception(f"No se pudo obtener: {e}")
    
    def actualizar(self, beneficiario_id, datos):
        try:
            connection = self.db.connect()
            cursor = connection.cursor()
            
            # Preparar campos
            nombre_completo = f"{datos.get('nombre', '')} {datos.get('apellido', '')}".strip()
            fecha_nac = datos.get('fecha_nacimiento') or None
            genero = datos.get('genero') or None
            observaciones = datos.get('observaciones') or None
            
            query = """UPDATE BENEFICIARIO 
                       SET NombreCompleto = ?, DniRuc = ?, FechaNacimiento = ?, Genero = ?, 
                           Telefono = ?, Direccion = ?, Distrito = ?, Provincia = ?, Region = ?,
                           CondicionVulnerabilidad = ?
                       WHERE Id_beneficiario = ?"""
            
            cursor.execute(query, (
                nombre_completo, 
                datos.get('numero_documento', datos.get('dni', '')), 
                fecha_nac,
                genero,
                datos.get('telefono', ''), 
                datos.get('direccion', ''), 
                datos.get('distrito', ''), 
                datos.get('provincia', ''), 
                datos.get('departamento', ''),
                observaciones,
                beneficiario_id
            ))
            
            connection.commit()
            filas = cursor.rowcount
            cursor.close()
            connection.close()
            return filas > 0
        except Exception as e:
            logger.error(f"Error: {e}")
            raise Exception(f"No se pudo actualizar: {e}")
    
    def crear(self, datos):
        try:
            connection = self.db.connect()
            cursor = connection.cursor()
            
            # Preparar campos
            nombre_completo = f"{datos.get('nombre', '')} {datos.get('apellido', '')}".strip()
            fecha_nac = datos.get('fecha_nacimiento') or None
            genero = datos.get('genero') or None
            observaciones = datos.get('observaciones') or None
            
            query = """INSERT INTO BENEFICIARIO 
                       (Tipo, DniRuc, NombreCompleto, FechaNacimiento, Genero, Telefono, 
                        Direccion, Distrito, Provincia, Region, CondicionVulnerabilidad, 
                        Estado, UsuarioRegistro) 
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, 'admin')"""
            
            cursor.execute(query, (
                datos.get('tipo', 'Persona'),
                datos.get('numero_documento', datos.get('dni', '')),
                nombre_completo,
                fecha_nac,
                genero,
                datos.get('telefono', ''),
                datos.get('direccion', ''),
                datos.get('distrito', ''),
                datos.get('provincia', ''),
                datos.get('departamento', ''),
                observaciones
            ))
            
            connection.commit()
            cursor.execute("SELECT @@IDENTITY")
            new_id = cursor.fetchone()[0]
            cursor.close()
            connection.close()
            return new_id
        except Exception as e:
            logger.error(f"Error: {e}")
            raise Exception(f"No se pudo crear: {e}")
    
    def eliminar(self, beneficiario_id):
        try:
            connection = self.db.connect()
            cursor = connection.cursor()
            query = "UPDATE BENEFICIARIO SET Estado = 0 WHERE Id_beneficiario = ?"
            cursor.execute(query, (beneficiario_id,))
            connection.commit()
            filas = cursor.rowcount
            cursor.close()
            connection.close()
            return filas > 0
        except Exception as e:
            logger.error(f"Error: {e}")
            raise Exception(f"No se pudo eliminar: {e}")
    
    def buscar(self, termino):
        try:
            connection = self.db.connect()
            cursor = connection.cursor()
            query = """SELECT Id_beneficiario, Tipo, DniRuc, NombreCompleto, FechaNacimiento, 
                              Genero, Telefono, Direccion, Distrito, Provincia, Region, 
                              NumFamiliares, CondicionVulnerabilidad, Estado, FechaRegistro 
                       FROM BENEFICIARIO 
                       WHERE (NombreCompleto LIKE ? OR DniRuc LIKE ?) 
                       ORDER BY NombreCompleto"""
            busq = f"%{termino}%"
            cursor.execute(query, (busq, busq))
            beneficiarios = []
            for row in cursor.fetchall():
                beneficiarios.append({
                    'id': row.Id_beneficiario,
                    'tipo': row.Tipo or 'Persona',
                    'numero_documento': row.DniRuc or '',
                    'nombre': row.NombreCompleto or '',
                    'apellido': '',
                    'fecha_nacimiento': row.FechaNacimiento.strftime('%Y-%m-%d') if row.FechaNacimiento else '',
                    'genero': row.Genero or '',
                    'telefono': row.Telefono or '',
                    'direccion': row.Direccion or '',
                    'distrito': row.Distrito or '',
                    'provincia': row.Provincia or '',
                    'departamento': row.Region or '',
                    'numero_miembros_familia': row.NumFamiliares or 1,
                    'condicion_economica': row.CondicionVulnerabilidad or '',
                    'fecha_registro': row.FechaRegistro.strftime('%Y-%m-%d %H:%M:%S') if row.FechaRegistro else '',
                    'activo': row.Estado
                })
            cursor.close()
            connection.close()
            logger.info(f"Búsqueda '{termino}': {len(beneficiarios)} resultados")
            return beneficiarios
        except Exception as e:
            logger.error(f"Error buscando: {e}")
            raise Exception(f"No se pudo buscar: {e}")
