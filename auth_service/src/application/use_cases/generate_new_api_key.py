from datetime import datetime
import uuid
from src.domain.entities.api_key import ApiKey
from src.domain.repositories.application_repository import ApplicationRepository
from src.domain.repositories.company_repository import CompanyRepository
from src.domain.repositories.api_key_repository import ApiKeyRepository
from src.domain.value_objects.api_key_value import ApiKeyValue
from src.domain.value_objects.secret_key_value import SecretKeyValue
from src.domain.value_objects.api_key_prefix import ApiKeyPrefix
from src.infrastructure.messaging.rabbitmq_client import RabbitMQClient

class GenerateNewApiKeyUseCase:
    def __init__(self, application_repo: ApplicationRepository, company_repo: CompanyRepository, api_key_repo: ApiKeyRepository, rabbitmq_client: RabbitMQClient):
        self.application_repo = application_repo
        self.company_repo = company_repo
        self.api_key_repo = api_key_repo
        self.rabbitmq_client = rabbitmq_client

    def execute(self, application_id: str) -> dict:
        application = self.application_repo.get_by_id(application_id)
        if not application:
            self._publish_log(f"Intento de generar key para aplicacion inexistente: {application_id}", "error")
            raise ValueError(f"Aplicacion {application_id} no existe")

        if not application.is_active:
            self._publish_log(f"Intento de generar key para aplicacion inactiva: {application_id}", "error")
            raise ValueError(f"Aplicacion {application_id} esta inactiva")

        company = self.company_repo.get_by_id(str(application.company_id))
        if not company or not company.is_active:
            self._publish_log(f"Empresa inactiva o inexistente: {application.company_id}", "error")
            raise ValueError(f"Empresa esta inactiva")

        prefix = ApiKeyPrefix.generate(application.platform, application.environment)
        api_key_value_obj = ApiKeyValue()
        key_value = f"{prefix}{str(api_key_value_obj)}"

        # Generar secret key
        secret_key_obj = SecretKeyValue()
        secret_key = str(secret_key_obj)
        secret_key_hash = SecretKeyValue.hash_secret(secret_key)

        api_key = ApiKey(
            id=None,
            key_value=key_value,
            secret_key_hash=secret_key_hash,
            company_id=application.company_id,
            application_id=application.id,
            created_at=datetime.utcnow(),
            expires_at=None,
            last_used_at=None,
            is_active=True
        )

        created_api_key = self.api_key_repo.create(api_key)

        self._publish_log(f"Nueva API key generada para aplicacion: {application_id}", "info")
        self._send_generation_email(company, application, created_api_key, secret_key)

        # Retornar ambas claves (IMPORTANTE: solo se mostrarán una vez)
        return {
            'api_key': created_api_key.key_value,
            'secret_key': secret_key
        }

    def _send_generation_email(self, company, application, api_key, secret_key):
        html_body = f"""
        <html>
          <body style="font-family: Arial, sans-serif;">
            <h1>Nueva API Key generada</h1>
            <p><strong>Aplicacion:</strong> {application.name}</p>
            <p><strong>Plataforma:</strong> {application.platform}</p>
            <p><strong>Ambiente:</strong> {application.environment}</p>
            <hr>
            <h2 style="color: #e74c3c;">Credenciales (Guardar en lugar seguro)</h2>
            <p><strong>API Key (Identificador):</strong> <code>{api_key.key_value}</code></p>
            <p><strong>Secret Key (Contraseña):</strong> <code>{secret_key}</code></p>
            <br>
            <p style="background-color: #fff3cd; padding: 10px; border-left: 4px solid #ffc107;">
              <strong>⚠️ IMPORTANTE:</strong> Esta es la única vez que podrás ver la Secret Key.
              Guárdala en un lugar seguro. Necesitarás ambas claves (API Key + Secret Key) para autenticarte.
            </p>
            <br>
            <p><strong>Recomendacion:</strong> Actualiza tu aplicacion con ambas claves. Las keys anteriores seguiran funcionando hasta que las revoques manualmente.</p>
          </body>
        </html>
        """

        self.rabbitmq_client.publish('emails', {
            'to_email': company.email,
            'subject': 'Nueva API Key y Secret Key generadas',
            'html_body': html_body
        })

    def _publish_log(self, message: str, level: str) -> None:
        log_message = {
            'service': 'auth-service',
            'level': level,
            'message': message
        }
        self.rabbitmq_client.publish('logs', log_message)