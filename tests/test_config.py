from app.core.config import settings


def test_testing_environment():
    # ① 验证 APP_ENV 为 testing
    assert settings.APP_ENV == "testing"
    # ② 验证 DATABASE_URL 为 sqlite://
    assert settings.DATABASE_URL == "sqlite://"
    # ③ 验证 SECRET_KEY 为刚才设置的测试密钥
    assert settings.SECRET_KEY == "test-only-secret-key-for-memomind-123456"
    # ④ 验证 REDIS_URL 为刚才设置的测试地址
    assert settings.REDIS_URL == "redis://127.0.0.1:6379/15"