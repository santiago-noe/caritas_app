# 🎓 EXPLICACIÓN DEL PROYECTO - SISTEMA CÁRITAS AYACUCHO
## Integración Base de Datos SQL Server con Aplicación Web

---

## 📋 RESUMEN EJECUTIVO

**Proyecto:** Sistema de Gestión de Donaciones para Cáritas Ayacucho  
**Tecnologías:** Python Flask + SQL Server  
**Base de Datos:** `Caritas` (SQL Server)

El sistema integra una aplicación web con una base de datos SQL Server utilizando **triggers, procedimientos almacenados, funciones y vistas** para garantizar la integridad de datos y automatizar procesos críticos del negocio.

---

## 🏗️ ARQUITECTURA DEL SISTEMA

### Componentes:
```
┌─────────────────────────────────────────────────────────────┐
│                    APLICACIÓN WEB (Flask)                   │
│  - Portal Donantes (puerto 5001)                            │
│  - Dashboard Administrador (puerto 5002)                    │
│  - Portal Público (puerto 5000)                             │
└────────────────────┬────────────────────────────────────────┘
                     │
                     │ pyodbc (Python ↔ SQL Server)
                     ▼
┌─────────────────────────────────────────────────────────────┐
│              BASE DE DATOS SQL SERVER "Caritas"             │
│                                                             │
│  📊 TABLAS (15)     ⚡ TRIGGERS (12)                        │
│  📝 VISTAS (8)      🔧 PROCEDIMIENTOS (7)                   │
│  🧮 FUNCIONES (5)   🔐 ROLES Y PERMISOS                     │
└─────────────────────────────────────────────────────────────┘
```

---

## ⚡ 1. TRIGGERS (Automatización de Procesos)

Los **triggers** son procedimientos que se ejecutan automáticamente cuando ocurre un evento (INSERT, UPDATE, DELETE) en una tabla.

### 📌 Triggers Implementados:

#### **A) trg_DescontarInventario** (DETALLE_DISTRIBUCION)
**Función:** Descuenta automáticamente del inventario cuando se asigna una entrega física

**¿Cuándo se ejecuta?** Cuando se inserta un registro en `DETALLE_DISTRIBUCION`

**Código SQL:**
```sql
CREATE TRIGGER trg_DescontarInventario
ON DETALLE_DISTRIBUCION
AFTER INSERT
AS
BEGIN
    -- Solo descuenta si es entrega física
    IF @TipoEntrega = 'Fisica'
    BEGIN
        UPDATE b
        SET Cantidad = b.Cantidad - i.Cantidad,
            Estado = CASE
                WHEN (b.Cantidad - i.Cantidad) = 0 THEN 'Agotado'
                WHEN (b.Cantidad - i.Cantidad) < 10 THEN 'Stock Bajo'
                ELSE b.Estado
            END
        FROM BIEN b
        INNER JOIN inserted i ON b.Id_bien = i.Id_bien;
    END
END;
```

**Uso en la aplicación web:**
```python
# app/infrastructure/repositories/entrega_repository.py
# Cuando el administrador crea una distribución:
cursor.execute("""
    INSERT INTO DETALLE_DISTRIBUCION (Id_distribucion, Id_bien, Cantidad)
    VALUES (?, ?, ?)
""", (distribucion_id, bien_id, cantidad))
# ↑ El trigger se ejecuta automáticamente y descuenta el stock
```

---

#### **B) trg_ValidarStockDistribucion** (DETALLE_DISTRIBUCION)
**Función:** Valida que haya suficiente stock antes de permitir una distribución

**¿Cuándo se ejecuta?** ANTES de insertar en `DETALLE_DISTRIBUCION`

**Código SQL:**
```sql
CREATE TRIGGER trg_ValidarStockDistribucion
ON DETALLE_DISTRIBUCION
INSTEAD OF INSERT
AS
BEGIN
    -- Verifica stock disponible
    IF EXISTS (
        SELECT 1 FROM inserted i
        INNER JOIN BIEN b ON i.Id_bien = b.Id_bien
        WHERE b.Cantidad < i.Cantidad
    )
    BEGIN
        RAISERROR('Stock insuficiente', 16, 1);
        ROLLBACK TRANSACTION;
        RETURN;
    END
    
    -- Si hay stock, permite la inserción
    INSERT INTO DETALLE_DISTRIBUCION (Id_distribucion, Id_bien, Cantidad)
    SELECT Id_distribucion, Id_bien, Cantidad FROM inserted;
END;
```

**Resultado:** Previene asignaciones imposibles (ej: asignar 100 frazadas cuando solo hay 50)

---

#### **C) trg_AuditarBienes** (BIEN)
**Función:** Registra todos los cambios en el inventario para auditoría

**Código SQL:**
```sql
CREATE TRIGGER trg_AuditarBienes
ON BIEN
AFTER INSERT, UPDATE
AS
BEGIN
    INSERT INTO AUDITORIA_BIENES (Id_bien, Operacion, CantidadAnterior, CantidadNueva, Usuario, Fecha)
    SELECT i.Id_bien, 'UPDATE', d.Cantidad, i.Cantidad, SYSTEM_USER, GETDATE()
    FROM inserted i
    INNER JOIN deleted d ON i.Id_bien = d.Id_bien
    WHERE d.Cantidad <> i.Cantidad;
END;
```

**Uso:** Permite rastrear quién modificó el inventario y cuándo

---

#### **D) trg_ActualizarMontoRecaudado** (DONACION)
**Función:** Actualiza automáticamente el monto total recaudado en la campaña

**Código SQL:**
```sql
CREATE TRIGGER trg_ActualizarMontoRecaudado
ON DONACION
AFTER INSERT
AS
BEGIN
    UPDATE c
    SET MontoRecaudado = MontoRecaudado + i.MontoTotal
    FROM CAMPANIA c
    INNER JOIN inserted i ON c.Id_campania = i.Id_campania
    WHERE i.TipoDonacion = 'Monetaria';
END;
```

**Uso en web:**
```python
# Cuando un donante registra una donación de dinero
cursor.execute("INSERT INTO DONACION (...) VALUES (...)")
# El trigger actualiza automáticamente el total de la campaña
```

---

#### **Otros Triggers:**
- `trg_ValidarBeneficiario` - Valida datos de beneficiarios
- `trg_AlertarVencimiento` - Alerta sobre productos próximos a vencer
- `trg_AuditarDistribucion` - Audita distribuciones
- `trg_ValidarFechasCampania` - Valida fechas de campañas

---

## 🔧 2. PROCEDIMIENTOS ALMACENADOS (Lógica de Negocio)

Los **procedimientos almacenados** encapsulan lógica compleja y garantizan consistencia.

### 📌 Procedimientos Implementados:

#### **A) sp_RegistrarDonacion**
**Función:** Registra una nueva donación (monetaria o en especie)

**Parámetros:**
```sql
CREATE PROCEDURE sp_RegistrarDonacion
    @Id_donante INT,
    @Id_campania INT,
    @TipoDonacion VARCHAR(20),
    @MontoTotal DECIMAL(10,2),
    @MetodoPago VARCHAR(50),
    @Comprobante VARCHAR(255)
AS
BEGIN
    BEGIN TRANSACTION;
    
    -- Insertar donación
    INSERT INTO DONACION (Id_donante, Id_campania, TipoDonacion, MontoTotal, ...)
    VALUES (@Id_donante, @Id_campania, @TipoDonacion, @MontoTotal, ...);
    
    -- Si es monetaria, actualizar campaña
    IF @TipoDonacion = 'Monetaria'
    BEGIN
        UPDATE CAMPANIA 
        SET MontoRecaudado = MontoRecaudado + @MontoTotal
        WHERE Id_campania = @Id_campania;
    END
    
    COMMIT TRANSACTION;
END;
```

**Uso en la aplicación:**
```python
# app/application/use_cases/registrar_donacion_monetaria.py
cursor.execute("""
    EXEC sp_RegistrarDonacion ?, ?, ?, ?, ?, ?
""", (id_donante, id_campania, tipo, monto, metodo, comprobante))
```

---

#### **B) sp_RegistrarDistribucion**
**Función:** Registra una distribución de bienes o dinero a beneficiarios

**Código SQL:**
```sql
CREATE PROCEDURE sp_RegistrarDistribucion
    @Id_campania INT,
    @Id_beneficiario INT,
    @TipoEntrega VARCHAR(20),
    @Detalles NVARCHAR(MAX) -- JSON con bienes
AS
BEGIN
    -- Crear registro de distribución
    INSERT INTO DISTRIBUCION (Id_campania, Id_beneficiario, TipoEntrega, Fecha, Estado)
    VALUES (@Id_campania, @Id_beneficiario, @TipoEntrega, GETDATE(), 'Completada');
    
    DECLARE @Id_distribucion INT = SCOPE_IDENTITY();
    
    -- Insertar detalles (JSON parseado)
    -- Esto activará automáticamente los triggers de validación y descuento
    
    SELECT @Id_distribucion AS Id_distribucion;
END;
```

**Uso:** El dashboard admin llama este procedimiento al asignar ayuda

---

#### **C) sp_ObtenerInventarioDisponible**
**Función:** Retorna el inventario disponible con alertas de stock bajo

**Código SQL:**
```sql
CREATE PROCEDURE sp_ObtenerInventarioDisponible
AS
BEGIN
    SELECT 
        Id_bien,
        Nombre,
        Categoria,
        Cantidad,
        UnidadMedida,
        Estado,
        CASE 
            WHEN Cantidad = 0 THEN 'AGOTADO'
            WHEN Cantidad < 10 THEN 'STOCK BAJO'
            ELSE 'DISPONIBLE'
        END AS Alerta
    FROM BIEN
    WHERE Estado IN ('Disponible', 'Stock Bajo', 'Reservado')
    ORDER BY 
        CASE WHEN Cantidad < 10 THEN 1 ELSE 2 END,
        Nombre;
END;
```

**Uso en web:**
```python
# Vista de inventario en el dashboard
cursor.execute("EXEC sp_ObtenerInventarioDisponible")
bienes = cursor.fetchall()
# Muestra tabla HTML con alertas visuales
```

---

#### **Otros Procedimientos:**
- `sp_ReporteDonacionesPorPeriodo` - Genera reportes
- `sp_ActualizarEstadoBien` - Cambia estado de bienes
- `sp_ValidarBeneficiario` - Valida elegibilidad

---

## 🧮 3. FUNCIONES (Cálculos y Validaciones)

Las **funciones** retornan valores calculados y pueden usarse en consultas.

### 📌 Funciones Implementadas:

#### **A) fn_CalcularTotalDonaciones**
**Función:** Calcula el total donado por un donante

**Código SQL:**
```sql
CREATE FUNCTION fn_CalcularTotalDonaciones(@Id_donante INT)
RETURNS DECIMAL(10,2)
AS
BEGIN
    DECLARE @Total DECIMAL(10,2);
    
    SELECT @Total = SUM(MontoTotal)
    FROM DONACION
    WHERE Id_donante = @Id_donante AND TipoDonacion = 'Monetaria';
    
    RETURN ISNULL(@Total, 0);
END;
```

**Uso en SQL:**
```sql
SELECT 
    d.Nombre,
    dbo.fn_CalcularTotalDonaciones(d.Id_donante) AS TotalDonado
FROM DONANTE d;
```

**Uso en la aplicación:**
```python
# Mostrar estadísticas del donante
cursor.execute("""
    SELECT dbo.fn_CalcularTotalDonaciones(?) AS Total
""", (id_donante,))
total = cursor.fetchone()[0]
```

---

#### **B) fn_ObtenerStockDisponible**
**Función:** Retorna la cantidad disponible de un bien

**Código SQL:**
```sql
CREATE FUNCTION fn_ObtenerStockDisponible(@Id_bien INT)
RETURNS INT
AS
BEGIN
    DECLARE @Stock INT;
    
    SELECT @Stock = Cantidad
    FROM BIEN
    WHERE Id_bien = @Id_bien AND Estado IN ('Disponible', 'Stock Bajo');
    
    RETURN ISNULL(@Stock, 0);
END;
```

**Uso:** Validar antes de crear distribuciones

---

#### **C) fn_CalcularPorcentajeCampania**
**Función:** Calcula % de avance de una campaña

**Código SQL:**
```sql
CREATE FUNCTION fn_CalcularPorcentajeCampania(@Id_campania INT)
RETURNS DECIMAL(5,2)
AS
BEGIN
    DECLARE @Porcentaje DECIMAL(5,2);
    
    SELECT @Porcentaje = (MontoRecaudado * 100.0 / NULLIF(MetaMonetaria, 0))
    FROM CAMPANIA
    WHERE Id_campania = @Id_campania;
    
    RETURN ISNULL(@Porcentaje, 0);
END;
```

**Uso en dashboard:** Mostrar barras de progreso de campañas

---

#### **Otras Funciones:**
- `fn_ValidarDocumento` - Valida DNI/RUC
- `fn_CalcularEdad` - Calcula edad de beneficiario

---

## 📊 4. VISTAS (Consultas Reutilizables)

Las **vistas** son consultas SQL guardadas que simplifican el acceso a datos complejos.

### 📌 Vistas Implementadas:

#### **A) vw_InventarioDisponible**
**Función:** Muestra inventario actual con alertas

**Código SQL:**
```sql
CREATE VIEW vw_InventarioDisponible AS
SELECT 
    b.Id_bien,
    b.Nombre,
    b.Categoria,
    b.Cantidad,
    b.UnidadMedida,
    b.FechaVencimiento,
    CASE 
        WHEN b.FechaVencimiento < GETDATE() THEN 'VENCIDO'
        WHEN DATEDIFF(DAY, GETDATE(), b.FechaVencimiento) <= 30 THEN 'PRÓXIMO A VENCER'
        ELSE 'VIGENTE'
    END AS AlertaVencimiento,
    b.Estado
FROM BIEN b
WHERE b.Estado IN ('Disponible', 'Stock Bajo', 'Reservado');
```

**Uso en la aplicación:**
```python
# Vista de inventario
cursor.execute("SELECT * FROM vw_InventarioDisponible ORDER BY Nombre")
inventario = cursor.fetchall()
# Renderiza tabla HTML con colores según alertas
```

---

#### **B) vw_DonacionesConTransparencia**
**Función:** Muestra donaciones con información pública (para portal de transparencia)

**Código SQL:**
```sql
CREATE VIEW vw_DonacionesConTransparencia AS
SELECT 
    d.Id_donacion,
    d.Fecha,
    d.TipoDonacion,
    d.MontoTotal,
    c.Nombre AS Campania,
    -- Ocultar identidad del donante (privacidad)
    CASE d.TipoDonante
        WHEN 'Anónimo' THEN 'Donante Anónimo'
        ELSE LEFT(don.Nombre, 1) + '***'
    END AS DonanteParcial,
    d.Estado
FROM DONACION d
JOIN CAMPANIA c ON d.Id_campania = c.Id_campania
JOIN DONANTE don ON d.Id_donante = don.Id_donante
WHERE d.Estado = 'Completada';
```

**Uso:** Portal público de transparencia muestra donaciones sin exponer identidades

---

#### **C) vw_ReporteBeneficiarios**
**Función:** Estadísticas de beneficiarios con entregas recibidas

**Código SQL:**
```sql
CREATE VIEW vw_ReporteBeneficiarios AS
SELECT 
    b.Id_beneficiario,
    b.NumeroDocumento,
    b.Nombre + ' ' + b.Apellido AS NombreCompleto,
    b.Distrito,
    b.NumeroMiembrosFamilia,
    COUNT(d.Id_distribucion) AS TotalEntregas,
    SUM(CASE WHEN d.TipoEntrega = 'Monetaria' THEN d.MontoEconomico ELSE 0 END) AS TotalMonetarioRecibido,
    MAX(d.Fecha) AS UltimaEntrega
FROM BENEFICIARIO b
LEFT JOIN DISTRIBUCION d ON b.Id_beneficiario = d.Id_beneficiario
GROUP BY b.Id_beneficiario, b.NumeroDocumento, b.Nombre, b.Apellido, 
         b.Distrito, b.NumeroMiembrosFamilia;
```

**Uso:** Generar reportes de impacto social

---

#### **D) vw_EstadisticasCampanias**
**Función:** Dashboard de campañas con métricas

**Código SQL:**
```sql
CREATE VIEW vw_EstadisticasCampanias AS
SELECT 
    c.Id_campania,
    c.Nombre,
    c.FechaInicio,
    c.FechaFin,
    c.MetaMonetaria,
    c.MontoRecaudado,
    (c.MontoRecaudado * 100.0 / NULLIF(c.MetaMonetaria, 0)) AS PorcentajeAvance,
    COUNT(DISTINCT d.Id_donante) AS TotalDonantes,
    COUNT(d.Id_donacion) AS TotalDonaciones,
    c.Estado
FROM CAMPANIA c
LEFT JOIN DONACION d ON c.Id_campania = d.Id_campania
GROUP BY c.Id_campania, c.Nombre, c.FechaInicio, c.FechaFin, 
         c.MetaMonetaria, c.MontoRecaudado, c.Estado;
```

**Uso en web:**
```python
# Dashboard principal
cursor.execute("SELECT * FROM vw_EstadisticasCampanias WHERE Estado = 'Activa'")
campañas = cursor.fetchall()
# Muestra cards con barras de progreso
```

---

#### **Otras Vistas:**
- `vw_EntregasDetalladas` - Historial completo de entregas
- `vw_DonantesActivos` - Lista de donantes recurrentes
- `vw_AuditoriaBienes` - Trazabilidad de inventario

---

## 🔗 FLUJO DE INTEGRACIÓN WEB ↔ BASE DE DATOS

### Ejemplo Completo: **Registrar Donación en Especie**

#### 1️⃣ Usuario completa formulario web
```html
<!-- Portal Donante - templates/donante_portal/nueva_donacion.html -->
<form action="/donaciones/especie" method="POST">
    <select name="categoria">
        <option>Alimentos</option>
        <option>Ropa</option>
    </select>
    <input name="producto" placeholder="Producto">
    <input name="cantidad" type="number">
    <button type="submit">Donar</button>
</form>
```

#### 2️⃣ Flask recibe y procesa
```python
# donante_app.py
@app.route('/donaciones/especie', methods=['POST'])
def registrar_especie():
    categoria = request.form['categoria']
    producto = request.form['producto']
    cantidad = int(request.form['cantidad'])
    
    # Llamar al caso de uso
    resultado = registrar_donacion_especie.ejecutar(
        categoria, producto, cantidad
    )
```

#### 3️⃣ Caso de uso invoca procedimiento almacenado
```python
# app/application/use_cases/registrar_donacion_especie.py
def ejecutar(self, categoria, producto, cantidad):
    cursor.execute("""
        EXEC sp_RegistrarBien ?, ?, ?, ?, ?
    """, (id_donante, categoria, producto, cantidad, unidad))
    
    # Obtener ID generado
    cursor.execute("SELECT SCOPE_IDENTITY()")
    id_bien = cursor.fetchone()[0]
    
    connection.commit()
    return id_bien
```

#### 4️⃣ Procedimiento almacenado ejecuta lógica
```sql
CREATE PROCEDURE sp_RegistrarBien
    @Id_donante INT,
    @Categoria VARCHAR(50),
    @Nombre VARCHAR(100),
    @Cantidad INT,
    @UnidadMedida VARCHAR(20)
AS
BEGIN
    BEGIN TRANSACTION;
    
    -- Insertar bien en inventario
    INSERT INTO BIEN (Nombre, Categoria, Cantidad, UnidadMedida, Estado, FechaIngreso)
    VALUES (@Nombre, @Categoria, @Cantidad, @UnidadMedida, 'Disponible', GETDATE());
    
    DECLARE @Id_bien INT = SCOPE_IDENTITY();
    
    -- Registrar donación
    INSERT INTO DONACION (Id_donante, Id_bien, TipoDonacion, Fecha, Estado)
    VALUES (@Id_donante, @Id_bien, 'Especie', GETDATE(), 'Completada');
    
    COMMIT TRANSACTION;
    
    -- El trigger trg_AuditarBienes se ejecuta automáticamente
    -- y registra en AUDITORIA_BIENES
END;
```

#### 5️⃣ Triggers se ejecutan automáticamente
```sql
-- trg_AuditarBienes (en tabla BIEN)
-- Se ejecutó al hacer INSERT en BIEN
INSERT INTO AUDITORIA_BIENES (Id_bien, Operacion, CantidadNueva, Usuario, Fecha)
VALUES (@Id_bien, 'INSERT', @Cantidad, SYSTEM_USER, GETDATE());
```

#### 6️⃣ Respuesta al usuario
```python
# Flask renderiza respuesta
flash('¡Donación registrada exitosamente!', 'success')
return redirect('/donante/mis-donaciones')
```

---

## 📈 VENTAJAS DE ESTA ARQUITECTURA

### ✅ **Triggers**
- **Automatización:** Descuentos de inventario sin código Python
- **Consistencia:** Auditoría garantizada en cada cambio
- **Validación:** Previene errores antes de que ocurran

### ✅ **Procedimientos Almacenados**
- **Encapsulación:** Lógica compleja en la BD
- **Reutilización:** Un procedimiento usado por múltiples partes de la app
- **Performance:** Menos viajes BD ↔ Aplicación
- **Seguridad:** Los usuarios web no acceden directamente a tablas

### ✅ **Funciones**
- **Cálculos centralizados:** Misma lógica en reportes y dashboard
- **Legibilidad:** Consultas más simples
- **Mantenibilidad:** Cambiar lógica en un solo lugar

### ✅ **Vistas**
- **Simplificación:** Consultas complejas encapsuladas
- **Seguridad:** Ocultar columnas sensibles (contraseñas, datos personales)
- **Optimización:** SQL Server puede cachear resultados

---

## 📊 ESTADÍSTICAS DEL PROYECTO

| Componente | Cantidad | Ejemplos de Uso |
|------------|----------|-----------------|
| **Tablas** | 15 | DONACION, BIEN, DISTRIBUCION, BENEFICIARIO |
| **Triggers** | 12 | Descuento automático, Auditoría, Validaciones |
| **Procedimientos** | 7 | Registrar donaciones, Crear distribuciones |
| **Funciones** | 5 | Calcular totales, Validar documentos |
| **Vistas** | 8 | Inventario, Transparencia, Reportes |
| **Repositorios Python** | 6 | Conectan Flask con BD |
| **Casos de Uso** | 3 | Lógica de negocio de la app |

---

## 🎯 CONCLUSIÓN

El sistema integra **aplicación web (Python Flask)** con **base de datos SQL Server** utilizando:

1. **Triggers** → Automatización y validación automática
2. **Procedimientos** → Lógica de negocio centralizada
3. **Funciones** → Cálculos reutilizables
4. **Vistas** → Consultas simplificadas y seguras

Esta arquitectura garantiza:
- ✅ **Integridad de datos** (triggers validan antes de insertar)
- ✅ **Auditoría completa** (todos los cambios se registran)
- ✅ **Rendimiento** (menos viajes BD ↔ App)
- ✅ **Seguridad** (acceso controlado mediante procedimientos)
- ✅ **Mantenibilidad** (lógica centralizada en BD)

---

**Proyecto desarrollado por:** [Tu Nombre]  
**Curso:** Base de Datos  
**Fecha:** Diciembre 2025  
**Tecnologías:** Python Flask, SQL Server, HTML/CSS/JavaScript
