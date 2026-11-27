from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db.models import AlertRecord, DeviceRecord
from app.errors import DeviceAlreadyExistsError, DeviceNotFoundError
from app.models import AlertResponse, DeviceCreate, DeviceResponse


class MySqlDeviceRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    @staticmethod
    def _to_device(record: DeviceRecord) -> DeviceResponse:
        return DeviceResponse(
            device_id=record.device_id,
            name=record.name,
            device_type=record.device_type,
            ip_address=record.ip_address,
            status=record.status,
        )

    def add_device(self, device: DeviceCreate) -> DeviceResponse:
        record = DeviceRecord(**device.model_dump())
        self.session.add(record)
        try:
            self.session.commit()
            self.session.refresh(record)
        except IntegrityError as error:
            self.session.rollback()
            raise DeviceAlreadyExistsError(
                f"Device {device.device_id} already exists"
            ) from error
        except Exception:
            self.session.rollback()
            raise
        return self._to_device(record)

    def list_devices(self) -> list[DeviceResponse]:
        records = self.session.scalars(select(DeviceRecord).order_by(DeviceRecord.id)).all()
        return [self._to_device(record) for record in records]

    def get_device(self, device_id: str) -> DeviceResponse | None:
        record = self.session.scalar(
            select(DeviceRecord).where(DeviceRecord.device_id == device_id)
        )
        return self._to_device(record) if record is not None else None

    def update_status(self, device_id: str, status: str) -> DeviceResponse:
        record = self.session.scalar(
            select(DeviceRecord).where(DeviceRecord.device_id == device_id)
        )
        if record is None:
            raise DeviceNotFoundError(f"Device {device_id} not found")
        record.status = status
        try:
            self.session.commit()
            self.session.refresh(record)
        except Exception:
            self.session.rollback()
            raise
        return self._to_device(record)

    def save_alert(self, alert: AlertResponse) -> None:
        try:
            self.session.add(
                AlertRecord(
                    device_id=alert.device_id,
                    message=alert.message,
                    timestamp=alert.timestamp,
                )
            )
            self.session.commit()
        except Exception:
            self.session.rollback()
            raise

    def list_alerts(self) -> list[AlertResponse]:
        records = self.session.scalars(
            select(AlertRecord).order_by(AlertRecord.id)
        ).all()
        return [
            AlertResponse(
                device_id=record.device_id,
                message=record.message,
                timestamp=record.timestamp,
            )
            for record in records
        ]