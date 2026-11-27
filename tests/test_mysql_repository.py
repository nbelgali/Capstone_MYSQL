import os

import pytest
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

from app.db.models import AlertRecord, DeviceRecord
from app.db.session import Base
from app.models import DeviceCreate, StatusUpdate
from app.repositories.mysql_device_repository import MySqlDeviceRepository
from app.services.device_service import DeviceAlreadyExistsError, DeviceService


@pytest.fixture
def mysql_service():
    database_url = os.getenv("NETPULSE_TEST_DATABASE_URL")
    if not database_url:
        pytest.skip("Set NETPULSE_TEST_DATABASE_URL to run MySQL integration tests")
    database_name = make_url(database_url).database or ""
    if not database_name.endswith("_test"):
        pytest.fail("NETPULSE_TEST_DATABASE_URL must point to a database ending in _test")

    engine = create_engine(database_url, pool_pre_ping=True)
    Base.metadata.create_all(engine)
    try:
        with Session(engine, expire_on_commit=False) as session:
            session.query(AlertRecord).delete()
            session.query(DeviceRecord).delete()
            session.commit()
            yield DeviceService(MySqlDeviceRepository(session))
    finally:
        Base.metadata.drop_all(engine)
        engine.dispose()


def test_mysql_service_duplicate_and_offline_transition(mysql_service):
    device = DeviceCreate(
        device_id="MYSQL-TEST-1",
        name="Test Router",
        device_type="router",
        ip_address="192.168.10.2",
    )
    mysql_service.register(device)
    with pytest.raises(DeviceAlreadyExistsError):
        mysql_service.register(device)

    mysql_service.update_status(device.device_id, StatusUpdate(status="offline"))
    mysql_service.update_status(device.device_id, StatusUpdate(status="offline"))
    alerts = mysql_service.list_alerts()
    assert len(alerts) == 1
    assert alerts[0].device_id == device.device_id