
from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import DeclarativeBase, sessionmaker, relationship
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey, Enum, TypeDecorator, Numeric
import datetime

import inc

############################################
######       DATABASE API             ####
############################################

class Base(DeclarativeBase):
    pass

class ParkingSlot(Base):
    
    __tablename__ = 'parking_slots'
    slot_id = Column(Integer, primary_key=True)
    slot_number = Column(String(10), unique=True, nullable=False)
    vehicle_type = Column(Enum('motorbike', 'car'), nullable=False)
    is_available = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.datetime.now())
    updated_at = Column(DateTime, default=datetime.datetime.now(), onupdate=datetime.datetime.now())

    def to_dict(self):
        return {
            "slot_id": self.slot_id,
            "slot_number": self.slot_number,
            "vehicle_type": self.vehicle_type,
            "is_available": self.is_available
        }


class ParkingCard(Base):
    __tablename__ = 'parking_cards'
    card_id = Column(Integer, primary_key=True)
    card_uid = Column(String(50), unique=True, nullable=False)
    status = Column(Enum('active', 'blocked', 'lost'), default='active')
    created_at = Column(DateTime, default=datetime.datetime.now())
    updated_at = Column(DateTime, default=datetime.datetime.now(), onupdate=datetime.datetime.now())



class RegisteredVehicle(Base):
    __tablename__ = 'registered_vehicles'
    id = Column(Integer, primary_key=True)
    owner_name = Column(String(100), nullable=False)
    license_plate = Column(String(20), unique=True, nullable=False)
    vehicle_type = Column(Enum('motorbike', 'car'), nullable=False)
    card_uid = Column(String(50), ForeignKey('parking_cards.card_uid'), nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.now())
    updated_at = Column(DateTime, default=datetime.datetime.now(), onupdate=datetime.datetime.now())

    def to_dict(self):
        return {
            "id": self.id,
            "owner_name": self.owner_name,
            "license_plate": self.license_plate,    
            "vehicle_type": self.vehicle_type,
            "card_uid": self.card_uid,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }


class ParkingRecord(Base):
    __tablename__ = 'parking_records'
    record_id = Column(Integer, primary_key=True)
    card_uid = Column(String(50), ForeignKey('parking_cards.card_uid'))
    slot_id = Column(Integer, ForeignKey('parking_slots.slot_id'))
    license_plate = Column(String(20), nullable=False)
    entry_time = Column(DateTime, default=datetime.datetime.now())
    exit_time = Column(DateTime, nullable=True)
    total_fee = Column(Numeric(10, 2), default=0.00)
    created_at = Column(DateTime, default=datetime.datetime.now())
    updated_at = Column(DateTime, default=datetime.datetime.now(), onupdate=datetime.datetime.now())


class GuestCard(Base):
    """Thẻ xe vãng lai - giả lập thẻ RFID cho khách vãng lai"""
    __tablename__ = 'guest_cards'
    
    id = Column(Integer, primary_key=True)
    card_uid = Column(String(50), unique=True, nullable=False)
    vehicle_type = Column(Enum('motorbike', 'car'), nullable=False)
    status = Column(Enum('available', 'in_use'), default='available')
    created_at = Column(DateTime, default=datetime.datetime.now())
    updated_at = Column(DateTime, default=datetime.datetime.now(), onupdate=datetime.datetime.now())
    
    def to_dict(self):
        return {
            "id": self.id,
            "card_uid": self.card_uid,
            "vehicle_type": self.vehicle_type,
            "status": self.status,
            "display_name": f"{'MVL' if self.vehicle_type == 'motorbike' else 'CML'}-{self.card_uid}"
        }


class ParkingSettings(Base):
    """Cài đặt bãi xe thông minh"""
    __tablename__ = 'parking_settings'
    
    id = Column(Integer, primary_key=True)
    setting_key = Column(String(50), unique=True, nullable=False)
    setting_value = Column(String(255), nullable=False)
    setting_type = Column(String(20), default='string')
    description = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.now())
    updated_at = Column(DateTime, default=datetime.datetime.now(), onupdate=datetime.datetime.now())
    
    def to_dict(self):
        value = self.setting_value
        if self.setting_type == 'int':
            value = int(self.setting_value)
        elif self.setting_type == 'float':
            value = float(self.setting_value)
        elif self.setting_type == 'bool':
            value = self.setting_value.lower() in ('true', '1', 'yes')
        return {
            "id": self.id,
            "key": self.setting_key,
            "value": value,
            "type": self.setting_type,
            "description": self.description
        }


# Database connection
_engine = None
_SessionLocal = None

def get_database_url():
    """get URL connect database in config"""
    return inc.DATABASE_URL

def create_engine_instance():
    """create engine connect database"""
    global _engine
    if _engine is None:
        _engine = create_engine(get_database_url(), pool_size=20, max_overflow=20, pool_recycle=3600)
    return _engine

def get_session():
    global _SessionLocal
    if _SessionLocal is None:
        engine = create_engine_instance()
        _SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    return _SessionLocal()

def init_db():
    engine = create_engine_instance()
    Base.metadata.create_all(engine)


def init_guest_cards(num_motorbike=10, num_car=5):
    """
    Khởi tạo thẻ xe vãng lai giả lập
    - MVL001, MVL002... cho xe máy vãng lai
    - CML001, CML002... cho ô tô vãng lai
    """
    session = get_session()
    try:
        for i in range(1, num_motorbike + 1):
            card_uid = f"MVL{i:03d}"
            existing = session.query(GuestCard).filter_by(card_uid=card_uid).first()
            if not existing:
                guest_card = GuestCard(
                    card_uid=card_uid,
                    vehicle_type='motorbike',
                    status='available'
                )
                session.add(guest_card)
                
                parking_card = session.query(ParkingCard).filter_by(card_uid=card_uid).first()
                if not parking_card:
                    parking_card = ParkingCard(card_uid=card_uid, status='active')
                    session.add(parking_card)
        
        for i in range(1, num_car + 1):
            card_uid = f"CML{i:03d}"
            existing = session.query(GuestCard).filter_by(card_uid=card_uid).first()
            if not existing:
                guest_card = GuestCard(
                    card_uid=card_uid,
                    vehicle_type='car',
                    status='available'
                )
                session.add(guest_card)
                
                parking_card = session.query(ParkingCard).filter_by(card_uid=card_uid).first()
                if not parking_card:
                    parking_card = ParkingCard(card_uid=card_uid, status='active')
                    session.add(parking_card)
        
        session.commit()
        print(f"Da khoi tao {num_motorbike} the xe may vang lai (MVL) va {num_car} the o to vang lai (CML)")
    except Exception as e:
        session.rollback()
        print(f"Loi khoi tao the vang lai: {e}")
    finally:
        session.close()


def get_available_guest_cards(vehicle_type=None):
    """Lấy danh sách thẻ vãng lai còn trống"""
    session = get_session()
    try:
        query = session.query(GuestCard).filter_by(status='available')
        if vehicle_type:
            query = query.filter_by(vehicle_type=vehicle_type)
        return [card.to_dict() for card in query.all()]
    finally:
        session.close()


def get_all_guest_cards():
    """Lấy tất cả thẻ vãng lai"""
    session = get_session()
    try:
        cards = session.query(GuestCard).all()
        return [card.to_dict() for card in cards]
    finally:
        session.close()


def set_guest_card_status(card_uid, status):
    """Cập nhật trạng thái thẻ vãng lai (available/in_use)"""
    session = get_session()
    try:
        card = session.query(GuestCard).filter_by(card_uid=card_uid).first()
        if card:
            card.status = status
            card.updated_at = datetime.datetime.now()
            session.commit()
            return True
        return False
    except Exception as e:
        session.rollback()
        print(f"Loi cap nhat trang thai the vang lai: {e}")
        return False
    finally:
        session.close()


def is_guest_card(card_uid):
    """Kiểm tra xem card_uid có phải là thẻ vãng lai không"""
    session = get_session()
    try:
        card = session.query(GuestCard).filter_by(card_uid=card_uid).first()
        return card is not None
    finally:
        session.close()


def get_guest_card_info(card_uid):
    """Lấy thông tin thẻ vãng lai"""
    session = get_session()
    try:
        card = session.query(GuestCard).filter_by(card_uid=card_uid).first()
        return card.to_dict() if card else None
    finally:
        session.close()


# ============== PARKING SETTINGS FUNCTIONS ==============

DEFAULT_SETTINGS = {
    'parking_name': {'value': 'Bãi xe Thông minh', 'type': 'string', 'desc': 'Tên bãi xe'},
    'parking_address': {'value': '123 Đường ABC, Quận XYZ', 'type': 'string', 'desc': 'Địa chỉ bãi xe'},
    'parking_phone': {'value': '0123456789', 'type': 'string', 'desc': 'Số điện thoại liên hệ'},
    'parking_email': {'value': 'contact@smartparking.vn', 'type': 'string', 'desc': 'Email liên hệ'},
    'fee_motorbike': {'value': '5000', 'type': 'int', 'desc': 'Phí gửi xe máy (VNĐ/lượt)'},
    'fee_car': {'value': '10000', 'type': 'int', 'desc': 'Phí gửi ô tô (VNĐ/lượt)'},
    'fee_motorbike_night': {'value': '10000', 'type': 'int', 'desc': 'Phí gửi xe máy qua đêm (VNĐ)'},
    'fee_car_night': {'value': '20000', 'type': 'int', 'desc': 'Phí gửi ô tô qua đêm (VNĐ)'},
    'fee_motorbike_monthly': {'value': '100000', 'type': 'int', 'desc': 'Phí gửi xe máy theo tháng (VNĐ)'},
    'fee_car_monthly': {'value': '500000', 'type': 'int', 'desc': 'Phí gửi ô tô theo tháng (VNĐ)'},
    'open_time': {'value': '06:00', 'type': 'string', 'desc': 'Giờ mở cửa'},
    'close_time': {'value': '22:00', 'type': 'string', 'desc': 'Giờ đóng cửa'},
    'night_start': {'value': '22:00', 'type': 'string', 'desc': 'Giờ bắt đầu tính phí qua đêm'},
    'night_end': {'value': '06:00', 'type': 'string', 'desc': 'Giờ kết thúc tính phí qua đêm'},
    'max_capacity_motorbike': {'value': '100', 'type': 'int', 'desc': 'Sức chứa tối đa xe máy'},
    'max_capacity_car': {'value': '50', 'type': 'int', 'desc': 'Sức chứa tối đa ô tô'},
    'allow_guest_vehicles': {'value': 'true', 'type': 'bool', 'desc': 'Cho phép xe vãng lai'},
    'warning_temp_high': {'value': '60', 'type': 'int', 'desc': 'Ngưỡng cảnh báo nhiệt độ cao (°C)'},
    'warning_temp_low': {'value': '5', 'type': 'int', 'desc': 'Ngưỡng cảnh báo nhiệt độ thấp (°C)'},
}


def init_parking_settings():
    """Khởi tạo cài đặt mặc định cho bãi xe"""
    session = get_session()
    try:
        for key, config in DEFAULT_SETTINGS.items():
            existing = session.query(ParkingSettings).filter_by(setting_key=key).first()
            if not existing:
                setting = ParkingSettings(
                    setting_key=key,
                    setting_value=config['value'],
                    setting_type=config['type'],
                    description=config['desc']
                )
                session.add(setting)
        session.commit()
        print("Da khoi tao cai dat mac dinh cho bai xe")
    except Exception as e:
        session.rollback()
        print(f"Loi khoi tao cai dat: {e}")
    finally:
        session.close()


def get_setting(key, default=None):
    """Lấy giá trị cài đặt theo key"""
    session = get_session()
    try:
        setting = session.query(ParkingSettings).filter_by(setting_key=key).first()
        if setting:
            if setting.setting_type == 'int':
                return int(setting.setting_value)
            elif setting.setting_type == 'float':
                return float(setting.setting_value)
            elif setting.setting_type == 'bool':
                return setting.setting_value.lower() in ('true', '1', 'yes')
            return setting.setting_value
        return default
    finally:
        session.close()


def set_setting(key, value, setting_type=None, description=None):
    """Cập nhật hoặc tạo mới cài đặt"""
    session = get_session()
    try:
        setting = session.query(ParkingSettings).filter_by(setting_key=key).first()
        if setting:
            setting.setting_value = str(value)
            if setting_type:
                setting.setting_type = setting_type
            if description:
                setting.description = description
            setting.updated_at = datetime.datetime.now()
        else:
            setting = ParkingSettings(
                setting_key=key,
                setting_value=str(value),
                setting_type=setting_type or 'string',
                description=description
            )
            session.add(setting)
        session.commit()
        return True
    except Exception as e:
        session.rollback()
        print(f"Loi cap nhat cai dat: {e}")
        return False
    finally:
        session.close()


def get_all_settings():
    """Lấy tất cả cài đặt"""
    session = get_session()
    try:
        settings = session.query(ParkingSettings).all()
        return {s.setting_key: s.to_dict() for s in settings}
    finally:
        session.close()


def get_parking_fees():
    """Lấy bảng phí gửi xe"""
    return {
        'motorbike': get_setting('fee_motorbike', 5000),
        'car': get_setting('fee_car', 10000),
        'motorbike_night': get_setting('fee_motorbike_night', 10000),
        'car_night': get_setting('fee_car_night', 20000),
        'motorbike_monthly': get_setting('fee_motorbike_monthly', 100000),
        'car_monthly': get_setting('fee_car_monthly', 500000),
    }


def get_parking_info():
    """Lấy thông tin bãi xe"""
    return {
        'name': get_setting('parking_name', 'Bãi xe Thông minh'),
        'address': get_setting('parking_address', ''),
        'phone': get_setting('parking_phone', ''),
        'email': get_setting('parking_email', ''),
        'open_time': get_setting('open_time', '06:00'),
        'close_time': get_setting('close_time', '22:00'),
        'max_capacity_motorbike': get_setting('max_capacity_motorbike', 100),
        'max_capacity_car': get_setting('max_capacity_car', 50),
        'allow_guest_vehicles': get_setting('allow_guest_vehicles', True),
    }