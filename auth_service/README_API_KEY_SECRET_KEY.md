# 🔐 Sistema API Key + Secret Key

## 📖 Descripción

Implementación de un sistema de autenticación de doble clave similar a **Cloudinary**, donde se requieren dos credenciales para autenticarse:

- **API Key** (Identificador público): Actúa como un "username", puede compartirse en configuraciones
- **Secret Key** (Clave secreta): Actúa como una "contraseña", debe mantenerse privada y segura

## ✨ Características Implementadas

### 🔒 Seguridad
- ✅ Secret key almacenada con hash SHA-256 (nunca en texto plano)
- ✅ Verificación segura mediante comparación de hashes
- ✅ Secret key solo se muestra UNA VEZ al momento de generarla
- ✅ Validación requiere ambas claves (API Key + Secret Key)

### 📧 Notificaciones
- ✅ Emails mejorados con advertencias de seguridad
- ✅ Instrucciones claras sobre el manejo de credenciales
- ✅ Notificaciones tanto en creación de aplicación como al generar nueva key

### 🏗️ Arquitectura
- ✅ Implementación siguiendo Domain-Driven Design (DDD)
- ✅ Separación en capas: Domain, Application, Infrastructure, Presentation
- ✅ Value Objects para encapsular lógica de generación y validación

---

## 📂 Archivos del Proyecto

### 🆕 Nuevos Archivos

| Archivo | Descripción |
|---------|-------------|
| [`src/domain/value_objects/secret_key_value.py`](src/domain/value_objects/secret_key_value.py) | Value object para generar, hashear y verificar secret keys |
| [`migration_add_secret_key.sql`](migration_add_secret_key.sql) | Script de migración SQL para agregar columna `secret_key_hash` |
| [`API_KEY_SECRET_KEY_IMPLEMENTATION.md`](API_KEY_SECRET_KEY_IMPLEMENTATION.md) | Documentación técnica detallada de la implementación |

### 🔄 Archivos Modificados

#### **Domain Layer**
- [`src/domain/entities/api_key.py`](src/domain/entities/api_key.py)
  - Agregado parámetro `secret_key_hash` al constructor
  - Almacena el hash de la secret key

#### **Application Layer**
- [`src/application/use_cases/generate_new_api_key.py`](src/application/use_cases/generate_new_api_key.py)
  - Genera secret key al crear API key
  - Hashea secret key antes de almacenar
  - Retorna tanto `api_key` como `secret_key` en la respuesta
  - Email actualizado con ambas credenciales

- [`src/application/use_cases/create_application.py`](src/application/use_cases/create_application.py)
  - Genera secret key al crear aplicación
  - Retorna tanto `api_key` como `secret_key`
  - Email de creación con advertencias de seguridad

- [`src/application/use_cases/validate_api_key.py`](src/application/use_cases/validate_api_key.py)
  - Acepta `secret_key` como parámetro adicional
  - Verifica que la secret key coincida con el hash almacenado
  - Retorna `valid: false` si la secret key es incorrecta

#### **Infrastructure Layer**
- [`src/infrastructure/persistence/models/api_key_model.py`](src/infrastructure/persistence/models/api_key_model.py)
  - Agregada columna `secret_key_hash VARCHAR(64)`

- [`src/infrastructure/persistence/repositories/api_key_repository_impl.py`](src/infrastructure/persistence/repositories/api_key_repository_impl.py)
  - Método `create()` incluye `secret_key_hash`
  - Método `_to_domain()` mapea `secret_key_hash`

#### **Presentation Layer**
- [`src/presentation/schemas/api_key_schema.py`](src/presentation/schemas/api_key_schema.py)
  - `ApiKeyResponseSchema`: agregado campo `secret_key`
  - `ApiKeyValidationRequestSchema`: agregado campo `secret_key`

- [`src/presentation/schemas/application_schema.py`](src/presentation/schemas/application_schema.py)
  - `ApiKeyResponseSchema`: agregado campo `secret_key`

- [`src/presentation/controllers/api_key_controller.py`](src/presentation/controllers/api_key_controller.py)
  - Endpoint `/validate` acepta `secret_key` en el request
  - Pasa `secret_key` al use case

- [`src/presentation/controllers/application_controller.py`](src/presentation/controllers/application_controller.py)
  - Endpoint `/{application_id}/generate-key` retorna `secret_key`
  - Mapea correctamente la respuesta del use case

---

## 🚀 Próximos Pasos

### 1️⃣ Ejecutar Migración de Base de Datos

```bash
# PostgreSQL
psql -U usuario -d nombre_database < migration_add_secret_key.sql

# Verificar que la migración se ejecutó correctamente
psql -U usuario -d nombre_database -c "SELECT COUNT(*) FROM api_keys WHERE secret_key_hash IS NULL;"
```

⚠️ **IMPORTANTE**: Esta migración marcará todas las API keys existentes como inactivas.

### 2️⃣ Actualizar el Gateway/Middleware

Si tienes un API Gateway que valida las API keys, debes actualizarlo para enviar tanto `key_value` como `secret_key`:

```python
# Antes
response = requests.post('/api-keys/validate', json={'key_value': api_key})

# Ahora
response = requests.post('/api-keys/validate', json={
    'key_value': api_key,
    'secret_key': secret_key
})
```

### 3️⃣ Notificar a Usuarios

Enviar notificación a todos los usuarios activos sobre:
- El nuevo sistema de seguridad
- Necesidad de generar nuevas API keys
- Las API keys antiguas ya no funcionarán

### 4️⃣ Actualizar Documentación de API

- Swagger/OpenAPI schemas
- Documentación para desarrolladores
- Guías de integración

### 5️⃣ Actualizar SDKs/Clientes (si existen)

Si tienes librerías cliente, actualízalas para manejar secret keys.

---

## 💻 Ejemplos de Uso

### 📝 1. Crear una Aplicación (genera API Key + Secret Key automáticamente)

**Request:**
```http
POST /applications
Headers:
  X-Company-ID: 550e8400-e29b-41d4-a716-446655440000
  Content-Type: application/json

Body:
{
  "name": "Mi Aplicación Web",
  "platform": "web",
  "environment": "production"
}
```

**Response:**
```json
{
  "application": {
    "id": "7c9e6679-7425-40de-944b-e07fc1f90ae7",
    "company_id": "550e8400-e29b-41d4-a716-446655440000",
    "name": "Mi Aplicación Web",
    "platform": "web",
    "environment": "production",
    "is_active": true,
    "created_at": "2025-11-27T10:30:00Z"
  },
  "api_key": "web_prod_KpXr4jGHnB2vL9mC3qYZ...",
  "secret_key": "s3cr3t_k3y_xYz789AbC..."
}
```

⚠️ **Guardar ambas credenciales inmediatamente - la secret key no se volverá a mostrar**

---

### 🔑 2. Generar Nueva API Key para una Aplicación Existente

**Request:**
```http
POST /applications/7c9e6679-7425-40de-944b-e07fc1f90ae7/generate-key
Headers:
  X-Company-ID: 550e8400-e29b-41d4-a716-446655440000
```

**Response:**
```json
{
  "api_key": "web_prod_NewKey123456789...",
  "secret_key": "new_s3cr3t_k3y_ABC123..."
}
```

---

### ✅ 3. Validar API Key + Secret Key

**Request:**
```http
POST /api-keys/validate
Content-Type: application/json

Body:
{
  "key_value": "web_prod_KpXr4jGHnB2vL9mC3qYZ...",
  "secret_key": "s3cr3t_k3y_xYz789AbC..."
}
```

**Response (Éxito):**
```json
{
  "valid": true,
  "company_id": "550e8400-e29b-41d4-a716-446655440000",
  "application_id": "7c9e6679-7425-40de-944b-e07fc1f90ae7"
}
```

**Response (Secret Key incorrecta):**
```json
{
  "valid": false,
  "company_id": null,
  "application_id": null
}
```

---

## 🔧 Integración en tu Aplicación

### Python

```python
import requests
import os

# 1. Generar credenciales (solo una vez)
def generate_credentials(company_id, app_id):
    response = requests.post(
        f'http://localhost:8000/applications/{app_id}/generate-key',
        headers={'X-Company-ID': company_id}
    )
    credentials = response.json()

    # Guardar en variables de entorno o archivo seguro
    print("⚠️ GUARDAR ESTAS CREDENCIALES DE FORMA SEGURA:")
    print(f"API_KEY={credentials['api_key']}")
    print(f"SECRET_KEY={credentials['secret_key']}")

    return credentials

# 2. Validar en cada request
def validate_credentials():
    api_key = os.getenv('API_KEY')
    secret_key = os.getenv('SECRET_KEY')

    response = requests.post(
        'http://localhost:8000/api-keys/validate',
        json={
            'key_value': api_key,
            'secret_key': secret_key
        }
    )

    result = response.json()
    if result['valid']:
        print("✅ Autenticación exitosa")
        return result
    else:
        print("❌ Credenciales inválidas")
        return None

# 3. Uso en tu aplicación
if __name__ == '__main__':
    # Validar antes de hacer operaciones
    auth = validate_credentials()
    if auth:
        # Proceder con la lógica de negocio
        pass
```

### JavaScript/Node.js

```javascript
// config.js
require('dotenv').config();

module.exports = {
  apiKey: process.env.API_KEY,
  secretKey: process.env.SECRET_KEY,
  authServiceUrl: process.env.AUTH_SERVICE_URL || 'http://localhost:8000'
};

// authService.js
const config = require('./config');

async function validateCredentials() {
  try {
    const response = await fetch(`${config.authServiceUrl}/api-keys/validate`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        key_value: config.apiKey,
        secret_key: config.secretKey
      })
    });

    const result = await response.json();

    if (result.valid) {
      console.log('✅ Autenticación exitosa');
      return result;
    } else {
      console.error('❌ Credenciales inválidas');
      return null;
    }
  } catch (error) {
    console.error('Error validando credenciales:', error);
    return null;
  }
}

// Middleware Express
async function authMiddleware(req, res, next) {
  const auth = await validateCredentials();

  if (auth && auth.valid) {
    req.companyId = auth.company_id;
    req.applicationId = auth.application_id;
    next();
  } else {
    res.status(401).json({ error: 'No autorizado' });
  }
}

module.exports = { validateCredentials, authMiddleware };

// app.js
const express = require('express');
const { authMiddleware } = require('./authService');

const app = express();

// Aplicar middleware de autenticación
app.use('/api', authMiddleware);

app.get('/api/protected', (req, res) => {
  res.json({
    message: 'Ruta protegida',
    companyId: req.companyId,
    applicationId: req.applicationId
  });
});

app.listen(3000);
```

### Archivo .env (ejemplo)

```bash
# Credenciales de autenticación
API_KEY=web_prod_KpXr4jGHnB2vL9mC3qYZ...
SECRET_KEY=s3cr3t_k3y_xYz789AbC...

# URL del servicio de autenticación
AUTH_SERVICE_URL=http://localhost:8000

# IMPORTANTE: Nunca commitear este archivo a git
# Agregarlo a .gitignore
```

---

## 🔐 Mejores Prácticas de Seguridad

### ✅ DO (Hacer)
- ✅ Almacenar credenciales en variables de entorno
- ✅ Usar archivos `.env` y agregarlos a `.gitignore`
- ✅ Rotar las secret keys periódicamente
- ✅ Generar nuevas keys si sospechas que fueron comprometidas
- ✅ Usar HTTPS en todas las comunicaciones
- ✅ Validar credenciales en cada request importante

### ❌ DON'T (No hacer)
- ❌ Hardcodear secret keys en el código
- ❌ Commitear secret keys en repositorios git
- ❌ Compartir secret keys por email o chat
- ❌ Exponer secret keys en logs o errores
- ❌ Usar la misma secret key en múltiples ambientes
- ❌ Almacenar secret keys en texto plano en base de datos

---

## 📊 Comparación: Antes vs Ahora

| Aspecto | Antes | Ahora |
|---------|-------|-------|
| **Autenticación** | Solo API Key | API Key + Secret Key |
| **Seguridad** | Baja (solo identificador) | Alta (identificador + contraseña) |
| **Almacenamiento** | API Key en texto plano | API Key + hash SHA-256 |
| **Validación** | 1 parámetro | 2 parámetros requeridos |
| **Exposición** | API Key visible siempre | Secret Key solo visible 1 vez |
| **Similar a** | - | Cloudinary, AWS, Stripe |

---

## 🐛 Troubleshooting

### Error: "Secret key incorrecta"
- Verifica que estés usando la secret key correcta
- La secret key solo se mostró una vez al generarla
- Si la perdiste, genera una nueva API key

### Error: "API key no encontrada"
- Verifica que la API key esté activa
- Las keys antiguas fueron desactivadas tras la migración
- Genera nuevas credenciales

### Error al ejecutar migración
```sql
-- Si ya existe la columna
ALTER TABLE api_keys DROP COLUMN IF EXISTS secret_key_hash;
-- Luego volver a ejecutar la migración
```

---

## 📞 Soporte

Para dudas o problemas con la implementación:
1. Revisar [`API_KEY_SECRET_KEY_IMPLEMENTATION.md`](API_KEY_SECRET_KEY_IMPLEMENTATION.md)
2. Verificar logs del servicio
3. Contactar al equipo de desarrollo

---

## 📝 Changelog

### [1.0.0] - 2025-11-27

#### Agregado
- Sistema de autenticación con API Key + Secret Key
- Value object `SecretKeyValue` para manejo de secret keys
- Hashing SHA-256 para almacenamiento seguro
- Validación de ambas credenciales en cada request
- Emails mejorados con advertencias de seguridad
- Documentación completa de implementación

#### Modificado
- Entidad `ApiKey` ahora incluye `secret_key_hash`
- Use cases actualizados para generar y validar secret keys
- Schemas de presentación con campos adicionales
- Controllers para manejar nuevas credenciales

#### Seguridad
- Secret keys almacenadas con hash SHA-256
- Verificación segura mediante comparación de hashes
- Secret key solo visible una vez al generarla

---

**⚠️ RECORDATORIO IMPORTANTE**: Las API keys existentes fueron desactivadas. Todos los usuarios deben generar nuevas credenciales con el sistema API Key + Secret Key.
