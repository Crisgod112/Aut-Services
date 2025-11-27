-- Migration: Add secret_key_hash to api_keys table
-- Date: 2025-11-27
-- Description: Agrega la columna secret_key_hash para implementar el sistema de API Key + Secret Key

-- IMPORTANTE: Esta migración requiere acción manual
-- Las API keys existentes no tendrán secret_key_hash, por lo que deberás:
-- 1. Invalidar todas las API keys existentes
-- 2. Solicitar a los usuarios que generen nuevas API keys

-- Step 1: Agregar la columna secret_key_hash (permitir NULL temporalmente)
ALTER TABLE api_keys
ADD COLUMN secret_key_hash VARCHAR(64);

-- Step 2: Marcar todas las API keys existentes como inactivas (ya que no tienen secret_key)
UPDATE api_keys
SET is_active = false
WHERE secret_key_hash IS NULL;

-- Step 3: Hacer la columna NOT NULL para futuras inserciones
-- NOTA: Ejecuta este paso solo después de que todas las API keys activas tengan secret_key_hash
-- ALTER TABLE api_keys
-- ALTER COLUMN secret_key_hash SET NOT NULL;

-- Verificación: Contar API keys afectadas
SELECT
    COUNT(*) as total_keys,
    SUM(CASE WHEN is_active = true THEN 1 ELSE 0 END) as active_keys,
    SUM(CASE WHEN secret_key_hash IS NULL THEN 1 ELSE 0 END) as keys_without_secret
FROM api_keys;
