# 🏥 Sistema de Gestión de Donaciones - CÁRITAS

## 📋 Descripción del Proyecto

Aplicación web completa para la gestión de donaciones de Cáritas con las siguientes funcionalidades:

- ✅ **Registrar donaciones** recibidas (monetarias y en especie)
- ✅ **Asignar donaciones** a beneficiarios
- ✅ **Emitir reportes** por campaña
- ✅ **Gestión de donantes** y beneficiarios
- ✅ **Tracking de envíos** por courier
- ✅ **Transparencia total** con comprobantes digitales

---

## 🏗️ Arquitectura del Sistema

### **Arquitectura por Capas (Layered Architecture)**

```
┌─────────────────────────────────────────────────────────────┐
│                   PRESENTATION LAYER                        │
│              (Controllers, Templates, Static)               │
│         Flask Routes, HTML, CSS, JavaScript                 │
└────────────────────────┬────────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────────┐
│                   APPLICATION LAYER                         │
│                    (Use Cases / Services)                   │
│     Orquesta la lógica de negocio y coordina operaciones   │
└────────────────────────┬────────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────────┐
│                     DOMAIN LAYER                            │
│              (Models, Business Logic)                       │
│    Entidades del dominio, reglas de negocio, servicios     │
└────────────────────────┬────────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────────┐
│                 INFRASTRUCTURE LAYER                        │
│          (Database, Repositories, External APIs)            │
│      Conexión a SQL Server, implementación de repos        │
└─────────────────────────────────────────────────────────────┘
```

---

## 📁 Estructura del Proyecto

```
CARITAS_APP/
│
├── 📂 app/                          # Código fuente principal
│   │
│   ├── 📂 domain/                   # CAPA DE DOMINIO
│   │   ├── 📂 models/               # Entidades del dominio
│   │   │   ├── donante.py          # Entidad Donante
│   │   │   ├── donacion.py         # Entidad Donación
│   │   │   ├── beneficiario.py     # Entidad Beneficiario
│   │   │   ├── entrega.py          # Entidad Entrega
│   │   │   ├── campana.py          # Entidad Campaña
│   │   │   └── envio.py            # Entidad Envío
│   │   │
│   │   └── 📂 services/             # Servicios de dominio
│   │       ├── donacion_service.py # Lógica de negocio de donaciones
│   │       ├── entrega_service.py  # Lógica de negocio de entregas
│   │       └── reporte_service.py  # Lógica de reportes
│   │
│   ├── 📂 application/              # CAPA DE APLICACIÓN
│   │   └── 📂 use_cases/            # Casos de uso
│   │       ├── registrar_donacion_monetaria.py
│   │       ├── registrar_donacion_especie.py
│   │       ├── asignar_donacion_beneficiario.py
│   │       ├── generar_reporte_campana.py
│   │       ├── registrar_envio.py
│   │       └── listar_donaciones.py
│   │
│   ├── 📂 infrastructure/           # CAPA DE INFRAESTRUCTURA
│   │   ├── 📂 database/             # Configuración de BD
│   │   │   ├── connection.py       # Conexión SQL Server
│   │   │   └── config.py           # Configuración
│   │   │
│   │   └── 📂 repositories/         # Implementación de repositorios
│   │       ├── donante_repository.py
│   │       ├── donacion_repository.py
│   │       ├── beneficiario_repository.py
│   │       ├── entrega_repository.py
│   │       ├── campana_repository.py
│   │       └── envio_repository.py
│   │
│   └── 📂 presentation/             # CAPA DE PRESENTACIÓN
│       ├── 📂 controllers/          # Controladores Flask
│       │   ├── donacion_controller.py
│       │   ├── beneficiario_controller.py
│       │   ├── entrega_controller.py
│       │   ├── reporte_controller.py
│       │   └── home_controller.py
│       │
│       ├── 📂 templates/            # Plantillas HTML
│       │   ├── base.html           # Plantilla base
│       │   ├── index.html          # Dashboard principal
│       │   ├── donaciones/         # Templates de donaciones
│       │   ├── beneficiarios/      # Templates de beneficiarios
│       │   ├── entregas/           # Templates de entregas
│       │   └── reportes/           # Templates de reportes
│       │
│       └── 📂 static/               # Archivos estáticos
│           ├── 📂 css/              # Estilos CSS
│           │   └── styles.css
│           └── 📂 js/               # JavaScript
│               └── app.js
│
├── 📂 config/                       # Configuraciones
│   ├── settings.py                 # Configuración general
│   └── database.ini                # Configuración de BD
│
├── 📂 tests/                        # Tests unitarios
│   ├── test_donacion_service.py
│   ├── test_entrega_service.py
│   └── test_repositories.py
│
├── 📄 app.py                        # Punto de entrada principal
├── 📄 requirements.txt              # Dependencias Python
├── 📄 .env.example                  # Ejemplo de variables de entorno
└── 📄 README.md                     # Este archivo
```

---

## 🔧 Tecnologías Utilizadas

### Backend:
- **Python 3.9+**
- **Flask** - Framework web ligero
- **pyodbc** - Conexión a SQL Server
- **python-dotenv** - Variables de entorno

### Frontend:
- **HTML5**
- **CSS3** (Bootstrap 5)
- **JavaScript** (vanilla + jQuery)

### Base de Datos:
- **SQL Server 2016+**
- **Base de datos CaritasDB** (ya creada)

---

## 📦 Instalación

### 1. Requisitos Previos

- Python 3.9 o superior
- SQL Server 2016+ con la base de datos CaritasDB instalada
- Driver ODBC para SQL Server

### 2. Clonar/Descargar el Proyecto

```bash
cd C:\Users\USUARIO\Documents\SERIE 300-PAR\BASE DE DATOS\PROYECTO FINAL\CARITAS_APP
```

### 3. Crear Entorno Virtual

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 4. Instalar Dependencias

```powershell
pip install -r requirements.txt
```

### 5. Configurar Base de Datos

Copiar `.env.example` a `.env` y configurar:

```env
DB_SERVER=localhost
DB_NAME=CaritasDB
DB_USER=tu_usuario
DB_PASSWORD=tu_contraseña
DB_DRIVER=ODBC Driver 17 for SQL Server
SECRET_KEY=tu_clave_secreta_aqui
```

### 6. Ejecutar la Aplicación

```powershell
python app.py
```

La aplicación estará disponible en: **http://localhost:5000**

---

## 🎯 Funcionalidades Principales

### 1️⃣ **Registrar Donaciones**

#### Donaciones Monetarias:
- Registro con método de pago (Yape, Plin, Transferencia)
- Carga de comprobante digital (URL)
- Código de transacción
- Asignación a campaña (opcional)

#### Donaciones en Especie:
- Registro de alimentos, ropa, medicinas, etc.
- Control de cantidad y vencimiento
- Registro de envío por courier (opcional)
- URL de ticket de envío

### 2️⃣ **Asignar Donaciones a Beneficiarios**

- Selección de beneficiario
- Selección de donaciones disponibles
- Registro de entregas
- Comprobantes de entrega
- Estado de la entrega (Pendiente → Entregada)

### 3️⃣ **Emitir Reportes**

#### Por Campaña:
- Total recaudado
- Número de donantes
- Donaciones por tipo
- Gráficos de progreso

#### Por Período:
- Donaciones recibidas
- Entregas realizadas
- Beneficiarios atendidos

#### De Transparencia:
- Donaciones con comprobantes verificados
- Envíos en tránsito
- Estado de tracking

---

## 🖥️ Capturas de Pantalla

### Dashboard Principal
```
┌────────────────────────────────────────────────────────────┐
│  🏠 CÁRITAS - Sistema de Gestión de Donaciones            │
├────────────────────────────────────────────────────────────┤
│                                                            │
│  📊 Estadísticas Generales                                │
│  ┌──────────┬──────────┬──────────┬──────────┐          │
│  │ Donantes │Donaciones│Beneficiar│ Entregas │          │
│  │   150    │   1,234  │   320    │   890    │          │
│  └──────────┴──────────┴──────────┴──────────┘          │
│                                                            │
│  💰 Monto Total Recaudado: S/ 125,450.00                 │
│  📦 Donaciones en Almacén: 456 items                      │
│  ⚠️  Alertas de Vencimiento: 12 productos                 │
│                                                            │
└────────────────────────────────────────────────────────────┘
```

---

## 🔐 Seguridad

- Validación de datos en cliente y servidor
- Protección contra SQL Injection (uso de parámetros)
- Manejo seguro de archivos
- Variables de entorno para credenciales
- Control de errores y logs

---

## 🧪 Testing

Ejecutar tests:

```powershell
python -m pytest tests/
```

---

## 📚 Documentación Adicional

### Arquitectura:
- Ver `ARQUITECTURA.md` para detalles de la arquitectura por capas

### API:
- Ver `API_REFERENCE.md` para documentación de endpoints

### Base de Datos:
- Ver carpeta `CARITAS_BACK` para scripts SQL completos

---

## 🤝 Contribuir

1. Fork el proyecto
2. Crear rama de feature (`git checkout -b feature/nueva-funcionalidad`)
3. Commit cambios (`git commit -am 'Agregar funcionalidad'`)
4. Push a la rama (`git push origin feature/nueva-funcionalidad`)
5. Crear Pull Request

---

## 📄 Licencia

Proyecto educativo - Cáritas Perú

---

## 👥 Autores

Desarrollado para el sistema de gestión de donaciones de Cáritas

---

## 📞 Soporte

Para soporte técnico, revisar:
- 📖 Documentación completa en `/docs`
- 🗂️ Scripts de BD en `/CARITAS_BACK`
- 💡 Ejemplos en `/tests`

---

**✨ Sistema completo listo para gestionar donaciones con transparencia total ✨**
