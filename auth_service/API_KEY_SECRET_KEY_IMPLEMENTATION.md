# Implementación de API Key + Secret Key

## 📋 Resumen

Se ha implementado un sistema de autenticación de dos claves similar a Cloudinary:
- **API Key**: Identificador público (puede compartirse en frontend)
- **Secret Key**: Clave secreta (debe mantenerse privada como una contraseña)

## 🔑 Funcionamiento

### Al crear una aplicación o generar una nueva API Key

**Request:** (Sin cambios)
```http
POST /applications/{application_id}/generate-key
Headers:
  X-Company-ID: {company_id}
```

**Response:**
```json
{
  "api_key": "prefix_123abc...",
  "secret_key": "xyz789..."
}
```

⚠️ **IMPORTANTE**: La `secret_key` solo se muestra UNA VEZ. El usuario debe guardarla de forma segura.

### Al validar una API Key

**Request anterior:**
```json
{
  "key_value": "prefix_123abc..."
}
```

**Request nuevo:**
```json
{
  "key_value": "prefix_123abc...",
  "secret_key": "xyz789..."
}
```

**Response:** (Sin cambios)
```json
{
  "valid": true,
  "company_id": "uuid",
  "application_id": "uuid"
}
```

## 🔒 Seguridad

1. **Hash SHA-256**: La secret key se almacena hasheada en la base de datos (nunca en texto plano)
2. **Verificación**: Al validar, se hashea la secret key recibida y se compara con el hash almacenado
3. **Una sola vez**: La secret key solo se muestra al momento de crearla

## 📝 Archivos Modificados

### Domain Layer
- ✅ `src/domain/entities/api_key.py` - Agregado campo `secret_key_hash`
- ✅ `src/domain/value_objects/secret_key_value.py` - **NUEVO** - Value object para secret keys

### Application Layer
- ✅ `src/application/use_cases/generate_new_api_key.py` - Genera y retorna secret_key
- ✅ `src/application/use_cases/create_application.py` - Genera secret_key al crear app
- ✅ `src/application/use_cases/validate_api_key.py` - Valida secret_key

### Infrastructure Layer
- ✅ `src/infrastructure/persistence/models/api_key_model.py` - Agregada columna `secret_key_hash`
- ✅ `src/infrastructure/persistence/repositories/api_key_repository_impl.py` - Manejo de secret_key_hash

### Presentation Layer
- ✅ `src/presentation/schemas/api_key_schema.py` - Schemas actualizados
- ✅ `src/presentation/schemas/application_schema.py` - Schema de respuesta actualizado
- ✅ `src/presentation/controllers/api_key_controller.py` - Controller actualizado
- ✅ `src/presentation/controllers/application_controller.py` - Controller actualizado

## 🗄️ Migración de Base de Datos

Ejecutar el script SQL:
```bash
psql -U usuario -d database < migration_add_secret_key.sql
```

⚠️ **IMPORTANTE**:
- Todas las API keys existentes serán marcadas como inactivas
- Los usuarios deberán generar nuevas API keys

## 🧪 Ejemplo de Uso

### Python
```python
import requests

# 1. Generar API Key (solo una vez)
response = requests.post(
    'http://localhost:8000/applications/{app_id}/generate-key',
    headers={'X-Company-ID': 'company-uuid'}
)
credentials = response.json()
# {'api_key': 'prefix_abc...', 'secret_key': 'xyz...'}

# 2. Guardar ambas credenciales de forma segura
API_KEY = credentials['api_key']
SECRET_KEY = credentials['secret_key']  # ¡NUNCA exponer en frontend!

# 3. Validar en cada request
validate_response = requests.post(
    'http://localhost:8000/api-keys/validate',
    json={
        'key_value': API_KEY,
        'secret_key': SECRET_KEY
    }
)
```

### JavaScript/Node.js
```javascript
// 1. Generar API Key (solo una vez)
const response = await fetch('/applications/{app_id}/generate-key', {
  method: 'POST',
  headers: {
    'X-Company-ID': 'company-uuid'
  }
});
const credentials = await response.json();
// {api_key: 'prefix_abc...', secret_key: 'xyz...'}

// 2. Guardar en variables de entorno (.env)
// API_KEY=prefix_abc...
// SECRET_KEY=xyz...

// 3. Validar en cada request
const validateResponse = await fetch('/api-keys/validate', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({
    key_value: process.env.API_KEY,
    secret_key: process.env.SECRET_KEY
  })
});
```

## 📧 Emails

Los emails ahora incluyen ambas claves con advertencias de seguridad:
- Se muestra claramente que la secret key solo se verá una vez
- Se recomienda guardarla en un lugar seguro
- Se explica que ambas claves son necesarias para autenticarse

## ✅ Checklist de Implementación

- [x] Crear value object SecretKeyValue
- [x] Modificar entidad ApiKey
- [x] Actualizar modelo de base de datos
- [x] Modificar GenerateNewApiKeyUseCase
- [x] Modificar CreateApplicationUseCase
- [x] Actualizar ValidateApiKeyUseCase
- [x] Actualizar schemas de presentación
- [x] Actualizar controllers
- [x] Crear script de migración SQL
- [ ] Ejecutar migración en base de datos
- [ ] Notificar a usuarios sobre cambio
- [ ] Actualizar documentación de API
- [ ] Actualizar clientes/SDKs si existen

## 🔄 Próximos Pasos

1. **Ejecutar la migración de base de datos**
2. **Notificar a todos los usuarios** que deben generar nuevas API keys
3. **Actualizar la documentación** de la API para reflejar los cambios
4. **Actualizar cualquier cliente/SDK** que uses para consumir el API
