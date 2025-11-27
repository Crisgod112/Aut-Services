from datetime import datetime
import uuid
from src.domain.entities.application import Application
from src.domain.entities.api_key import ApiKey
from src.domain.repositories.application_repository import ApplicationRepository
from src.domain.repositories.company_repository import CompanyRepository
from src.domain.repositories.api_key_repository import ApiKeyRepository
from src.domain.value_objects.api_key_value import ApiKeyValue
from src.domain.value_objects.secret_key_value import SecretKeyValue
from src.domain.value_objects.api_key_prefix import ApiKeyPrefix
from src.infrastructure.messaging.rabbitmq_client import RabbitMQClient
from src.application.dtos.application_dto import ApplicationDTO

class CreateApplicationUseCase:
    def __init__(self, application_repo: ApplicationRepository, company_repo: CompanyRepository, api_key_repo: ApiKeyRepository, rabbitmq_client: RabbitMQClient):
        self.application_repo = application_repo
        self.company_repo = company_repo
        self.api_key_repo = api_key_repo
        self.rabbitmq_client = rabbitmq_client

    def execute(self, company_id: str, name: str, platform: str, environment: str) -> dict:
        company = self.company_repo.get_by_id(company_id)
        if not company:
            self._publish_log(f"Intento de crear aplicacion para empresa inexistente: {company_id}", "error")
            raise ValueError(f"Empresa {company_id} no existe")

        if not company.is_active:
            self._publish_log(f"Intento de crear aplicacion para empresa inactiva: {company_id}", "error")
            raise ValueError(f"Empresa {company_id} esta inactiva")

        application = Application(
            id=None,
            company_id=uuid.UUID(company_id),
            name=name,
            platform=platform,
            environment=environment,
            is_active=True,
            created_at=datetime.utcnow()
        )

        created_application = self.application_repo.create(application)

        prefix = ApiKeyPrefix.generate(platform, environment)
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
            company_id=uuid.UUID(company_id),
            application_id=created_application.id,
            created_at=datetime.utcnow(),
            expires_at=None,
            last_used_at=None,
            is_active=True
        )

        created_api_key = self.api_key_repo.create(api_key)

        self._publish_log(f"Aplicacion creada: {created_application.name}", "info")
        self._send_creation_email(company, created_application, created_api_key, secret_key)

        application_dto = ApplicationDTO(
            str(created_application.id),
            str(created_application.company_id),
            created_application.name,
            created_application.platform,
            created_application.environment,
            created_application.is_active,
            created_application.created_at
        )

        return {
            'application': application_dto.to_dict(),
            'api_key': created_api_key.key_value,
            'secret_key': secret_key
        }

    def _send_creation_email(self, company, application, api_key, secret_key):
        html_body = f"""
        <html>
          <body style="font-family: Arial, sans-serif;">
            <h1>Nueva aplicacion creada</h1>
            <p><strong>Nombre:</strong> {application.name}</p>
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
          </body>
        </html>
        """

        self.rabbitmq_client.publish('emails', {
            'to_email': company.email,
            'subject': 'Nueva aplicacion creada exitosamente',
            'html_body': html_body
        })

    def _publish_log(self, message: str, level: str) -> None:
        log_message = {
            'service': 'auth-service',
            'level': level,
            'message': message
        }
        self.rabbitmq_client.publish('logs', log_message)