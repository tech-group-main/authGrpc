from sqlalchemy.ext.asyncio import AsyncSession, AsyncEngine
from sqlalchemy import select, update, insert

from datetime import datetime, timedelta

from src.models.auth_identities import AuthIdentitie, AuthProvider
from src.models.auth_users import AuthUsers
from src.models.refresh_tokens import RefreshToken
from src.schemes.auth_telegram_scheme import AuthIdentitieReturnScheme
from src.config import REFRESH_TOKEN_EXPIRE_DAYS


class AuthRepository:
    def __init__(self, engine: AsyncEngine):
        self.engine = engine

    async def get_user(self, provider: AuthProvider, provider_user_id: str) -> AuthIdentitieReturnScheme | None:
        """Получает пользователя из базы данных по Telegram ID.
        
        Args:
            provider (AuthProvider): Провайдер аутентификации
            provider_user_id (str): ID пользователя в провайдере
            
        Returns:
            Пользовательский объект или None, если пользователь не найден
        """
        async with AsyncSession(self.engine) as session:
            query = select(AuthIdentitie).where(
                AuthIdentitie.provider == provider, 
                AuthIdentitie.provider_user_id == provider_user_id
            )
            result = await session.execute(query)
            user = result.scalars().first()
            return AuthIdentitieReturnScheme.model_validate(user) if user else None

    async def create_user(
        self, 
        provider: AuthProvider, 
        provider_user_id: str
    ) -> AuthIdentitieReturnScheme:
        """Создает нового пользователя и его идентификатор в базе данных в одной транзакции.
        
        Args:
            provider (AuthProvider): Провайдер аутентификации
            provider_user_id (str): ID пользователя в провайдере
            
        Returns:
            Созданный объект идентификации пользователя
        """
        async with AsyncSession(self.engine) as session:
            new_auth_user = AuthUsers()
            session.add(new_auth_user)
            await session.flush() 

            new_identity = AuthIdentitie(
                user_id=new_auth_user.id,
                provider=provider,
                provider_user_id=provider_user_id
            )
            session.add(new_identity)
            await session.commit()
            await session.refresh(new_identity)
            return AuthIdentitieReturnScheme.model_validate(new_identity)
    
    async def create_refresh_token(
        self,
        user_id: str,
        user_agent: str | None,
        ip_address: str | None,
        client_app: str | None,
        auth_provider: AuthProvider,
        expires_in_days: int = REFRESH_TOKEN_EXPIRE_DAYS
    ) -> RefreshToken:
        async with AsyncSession(self.engine) as session:
            refresh = RefreshToken(
                user_id=user_id,
                user_agent=user_agent,
                ip_address=ip_address,
                client_app=client_app,
                auth_provider=auth_provider,
                expires_at=datetime.utcnow() + timedelta(days=expires_in_days)
            )
            session.add(refresh)
            await session.commit()
            await session.refresh(refresh)
            return refresh
    
    async def revoke_active_refresh_tokens(
        self,
        user_id: str,
        user_agent: str | None,
        client_app: str | None,
    ):
        async with AsyncSession(self.engine) as session:
            async with session.begin():
                stmt = (
                    update(RefreshToken)
                    .where(
                        RefreshToken.user_id == user_id,
                        RefreshToken.user_agent == user_agent,
                        RefreshToken.client_app == client_app,
                        RefreshToken.revoked.is_(False),
                        RefreshToken.expires_at > datetime.utcnow(),
                    )
                    .values(
                        revoked=True,
                        updated_at=datetime.utcnow(),
                    )
                )
                await session.execute(stmt)

    async def rotate_refresh_token(
        self,
        old_refresh_id: str,
        ip_address: str | None,
        user_agent: str | None,
        client_app: str | None,
    ) -> tuple[str, str]:  # возвращаем user_id и новый refresh_id

        async with AsyncSession(self.engine) as session:
            async with session.begin():
                # 1️⃣ Получаем старый refresh token
                stmt = (
                    select(RefreshToken)
                    .where(
                        RefreshToken.id == old_refresh_id,
                        RefreshToken.user_agent == user_agent,
                        RefreshToken.client_app == client_app,
                        RefreshToken.revoked.is_(False),
                        RefreshToken.expires_at > datetime.utcnow(),
                    )
                    .with_for_update()
                )
                result = await session.execute(stmt)
                old_refresh: RefreshToken | None = result.scalar_one_or_none()

                if not old_refresh:
                    raise ValueError("Invalid, expired or revoked refresh token")

                # 2️⃣ revoke старый токен
                old_refresh.revoked = True
                old_refresh.updated_at = datetime.utcnow()

                # 3️⃣ создаём новый refresh token
                new_refresh = RefreshToken(
                    user_id=old_refresh.user_id,
                    ip_address=ip_address,
                    user_agent=old_refresh.user_agent,
                    client_app=old_refresh.client_app,
                    auth_provider=old_refresh.auth_provider,
                    expires_at=datetime.utcnow() + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS),
                )

                session.add(new_refresh)
                await session.flush()  # UUIDv7 генерируется здесь

                return old_refresh.user_id, new_refresh.id  # <-- возвращаем только простые данные

    # async def revoke_refresh_token(self, refresh_id: str):
    #     async with AsyncSession(self.engine) as session:
    #         query = (
    #             update(RefreshToken)
    #             .where(
    #                 RefreshToken.id == refresh_id,
    #                 RefreshToken.revoked.is_(False),
    #             )
    #             .values(
    #                 revoked=True,
    #                 updated_at=datetime.utcnow()
    #             )
    #         )

    #         result = await session.execute(query)
    #         await session.commit()

    #         if result.rowcount == 0:
    #             raise ValueError("Refresh token already revoked or not found")