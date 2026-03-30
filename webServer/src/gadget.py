from flask import Blueprint, current_app, render_template, request, jsonify, abort, make_response, session
from flask.views import MethodView
import json
import datetime

import database as protuesDB

gadget_bp = Blueprint('gadget', __name__, 
                     url_prefix='',
                     template_folder='templates')

############################################
######       API SERVER             ####
############################################
class BaseView(MethodView):

    def __init__(self):
        """Khởi tạo controller"""
        self.db_session = protuesDB.get_session()


class htmlDashboard(BaseView):
    
    def get(self):
        vehicles = self.db_session.query(protuesDB.RegisteredVehicle).all()
        records = self.db_session.query(protuesDB.ParkingRecord).order_by(protuesDB.ParkingRecord.entry_time.desc()).all()
        slots = self.db_session.query(protuesDB.ParkingSlot).all()

        # Thống kê theo ngày
        daily_stats = {}
        for r in records:
            if r.entry_time:
                date_key = r.entry_time.strftime('%Y-%m-%d')
                if date_key not in daily_stats:
                    daily_stats[date_key] = {
                        'date': r.entry_time.strftime('%d/%m/%Y'),
                        'entries': 0,
                        'exits': 0,
                        'total_fee': 0,
                        'car_count': 0,
                        'moto_count': 0
                    }
                daily_stats[date_key]['entries'] += 1
                
                # Đếm theo loại xe
                vehicle = self.db_session.query(protuesDB.RegisteredVehicle).filter_by(card_uid=r.card_uid).first()
                if vehicle:
                    if vehicle.vehicle_type == 'car':
                        daily_stats[date_key]['car_count'] += 1
                    else:
                        daily_stats[date_key]['moto_count'] += 1
                
                guest_card = self.db_session.query(protuesDB.GuestCard).filter_by(card_uid=r.card_uid).first()
                if guest_card:
                    if guest_card.vehicle_type == 'car':
                        daily_stats[date_key]['car_count'] += 1
                    else:
                        daily_stats[date_key]['moto_count'] += 1

                if r.exit_time:
                    exit_date = r.exit_time.strftime('%Y-%m-%d')
                    if exit_date not in daily_stats:
                        daily_stats[exit_date] = {
                            'date': r.exit_time.strftime('%d/%m/%Y'),
                            'entries': 0,
                            'exits': 0,
                            'total_fee': 0,
                            'car_count': 0,
                            'moto_count': 0
                        }
                    daily_stats[exit_date]['exits'] += 1
                    daily_stats[exit_date]['total_fee'] += float(r.total_fee or 0)
        
        # Sắp xếp theo ngày giảm dần
        daily_stats_list = sorted(daily_stats.values(), key=lambda x: x['date'], reverse=True)
        
        # Tổng doanh thu
        total_revenue = sum(float(r.total_fee or 0) for r in records if r.exit_time)
        total_entries = len(records)
        total_exits = len([r for r in records if r.exit_time])
        
        self.db_session.close()
        return render_template('dashboard.html', 
                               vehicles=vehicles, 
                               records=records, 
                               slots=slots,
                               daily_stats=daily_stats_list,
                               total_revenue=total_revenue,
                               total_entries=total_entries,
                               total_exits=total_exits)


class htmlHistory(BaseView):
    
    def get(self):
        
        q = self.db_session.query(protuesDB.ParkingRecord).order_by(protuesDB.ParkingRecord.entry_time.desc())
        q = q.offset(1).limit(25)
        records = q.all()
        
        self.db_session.close()
        return render_template('history.html', 
                               records=records, 
                               )


class htmlRegister(BaseView):

    def get(self):
        vehicles = self.db_session.query(protuesDB.RegisteredVehicle).all()
        all_cards = self.db_session.query(protuesDB.ParkingCard).filter_by(status='active').all()
        used_card_uids = set(v.card_uid for v in vehicles if v.card_uid)
        available_cards = [c for c in all_cards if c.card_uid not in used_card_uids]
        return render_template('register.html', vehicles=vehicles, available_cards=available_cards, message=None)

    def post(self):
        message = ""
        action = request.form.get('action')
        license_plate = request.form.get('license_plate')
        owner_name = request.form.get('owner_name')
        vehicle_type = request.form.get('vehicle_type')
        card_uid = request.form.get('card_uid')
        
        if action == 'register':
            if card_uid:
                existing = self.db_session.query(protuesDB.RegisteredVehicle).filter_by(card_uid=card_uid).first()
                if existing:
                    message = "THẺ ĐÃ ĐƯỢC GÁN CHO XE KHÁC!"
                    vehicles = self.db_session.query(protuesDB.RegisteredVehicle).all()
                    all_cards = self.db_session.query(protuesDB.ParkingCard).filter_by(status='active').all()
                    used_card_uids = set(v.card_uid for v in vehicles if v.card_uid)
                    available_cards = [c for c in all_cards if c.card_uid not in used_card_uids]
                    return render_template('register.html', vehicles=vehicles, available_cards=available_cards, message=message)
            
            existing_plate = self.db_session.query(protuesDB.RegisteredVehicle).filter_by(license_plate=license_plate).first()
            if existing_plate:
                message = "BIỂN SỐ ĐÃ ĐƯỢC ĐĂNG KÝ!"
            else:
                try:
                    vehicle = protuesDB.RegisteredVehicle(
                        owner_name=owner_name,
                        license_plate=license_plate,
                        vehicle_type=vehicle_type,
                        card_uid=card_uid if card_uid else None
                    )
                    self.db_session.add(vehicle)
                    self.db_session.commit()
                    message = "ĐĂNG KÝ XE THÀNH CÔNG!"
                except Exception as e:
                    self.db_session.rollback()
                    message = f"Lỗi: {e}"
        elif action == 'delete':
            vehicle = self.db_session.query(protuesDB.RegisteredVehicle).filter_by(license_plate=license_plate).first()
            if vehicle:
                self.db_session.delete(vehicle)
                self.db_session.commit()
                message = "XÓA XE THÀNH CÔNG!"
            else:
                message = "KHÔNG TÌM THẤY XE ĐỂ XÓA."
        
        vehicles = self.db_session.query(protuesDB.RegisteredVehicle).all()
        all_cards = self.db_session.query(protuesDB.ParkingCard).filter_by(status='active').all()
        used_card_uids = set(v.card_uid for v in vehicles if v.card_uid)
        available_cards = [c for c in all_cards if c.card_uid not in used_card_uids]
        return render_template('register.html', vehicles=vehicles, available_cards=available_cards, message=message)


class htmlCardsManage(BaseView):

    def get(self):
        cards_residents = self.db_session.query(protuesDB.ParkingCard).all()
        cards_guest = self.db_session.query(protuesDB.GuestCard).all()

        cards = []
        for c in cards_residents:
            is_used = False
            q = self.db_session.query(protuesDB.ParkingRecord).filter_by(card_uid=c.card_uid)
            q = q.order_by(protuesDB.ParkingRecord.entry_time.desc()).first()
            if q is not None:
                is_used = q.entry_time is not None and q.exit_time is None

            is_registered = False
            q_r = self.db_session.query(protuesDB.RegisteredVehicle).filter_by(card_uid=c.card_uid).first()
            if q_r is not None:
                is_registered = True
            
            car = {
                'card_uid': c.card_uid,
                'status': c.status,
                'type': 'resident',
                'is_used': is_used,
                'is_registered': is_registered
            }
            cards.append(car)
        for c in cards_guest:

            q = self.db_session.query(protuesDB.ParkingRecord).filter_by(card_uid=c.card_uid)
            q = q.order_by(protuesDB.ParkingRecord.entry_time.desc()).first()
            is_used = False
            if q is not None:
                is_used = q.entry_time is not None and q.exit_time is None
            
            car = {
                'card_uid': c.card_uid,
                'status': 'active' if c.status in ['available', 'in_use'] else '',
                'type': 'guest',
                'is_used': is_used,
                'is_registered': False
            }
            cards.append(car)
        self.db_session.close()
        return render_template('car_manage.html', cards=cards, message=None)

    def post(self):
        message = ""
        card_uid = request.form.get('card_uid')
        if not card_uid:
            message = "VUI LÒNG NHẬP MÃ THẺ (CARD_UID)!"
        else:
            if card_uid.startswith('CML') or card_uid.startswith('VML'):
                existing = self.db_session.query(protuesDB.GuestCard).filter_by(card_uid=card_uid).first()
                if existing:
                    message = "MÃ THẺ KHÁCH ĐÃ TỒN TẠI!"
                else:
                    try:
                        guest_card = protuesDB.GuestCard(card_uid=card_uid, vehicle_type='car' if card_uid.startswith('CML') else 'motorbike')
                        self.db_session.add(guest_card)
                        self.db_session.commit()
                        message = "TẠO THẺ KHÁCH THÀNH CÔNG!"
                    except Exception as e:
                        self.db_session.rollback()
                        message = f"LỖI: {e}"
            else:
                existing = self.db_session.query(protuesDB.ParkingCard).filter_by(card_uid=card_uid).first()
                if existing:
                    message = "MÃ THẺ ĐÃ TỒN TẠI!"
                else:
                    try:
                        card = protuesDB.ParkingCard(card_uid=card_uid)
                        self.db_session.add(card)
                        self.db_session.commit()
                        message = "TẠO THẺ THÀNH CÔNG!"
                    except Exception as e:
                        self.db_session.rollback()
                        message = f"LỖI: {e}"
        cards_residents = self.db_session.query(protuesDB.ParkingCard).all()
        cards_guest = self.db_session.query(protuesDB.GuestCard).all()

        cards = []
        for c in cards_residents:

            is_used = False
            q = self.db_session.query(protuesDB.ParkingRecord).filter_by(card_uid=c.card_uid)
            q = q.order_by(protuesDB.ParkingRecord.entry_time.desc()).first()
            if q is not None:
                is_used = q.entry_time is not None and q.exit_time is None

            is_registered = False
            q_r = self.db_session.query(protuesDB.RegisteredVehicle).filter_by(card_uid=c.card_uid).first()
            if q_r is not None:
                is_registered = True

            car = {
                'card_uid': c.card_uid,
                'status': c.status,
                'type': 'resident',
                'is_used': is_used,
                'is_registered': is_registered
            }
            cards.append(car)
        for c in cards_guest:

            q = self.db_session.query(protuesDB.ParkingRecord).filter_by(card_uid=c.card_uid)
            q = q.order_by(protuesDB.ParkingRecord.entry_time.desc()).first()
            is_used = False
            if q is not None:
                is_used = q.entry_time is not None and q.exit_time is None
            
            car = {
                'card_uid': c.card_uid,
                'status': 'active' if c.status in ['available', 'in_use'] else '',
                'type': 'guest',
                'is_used': is_used,
                'is_registered': False
            }
            cards.append(car)

        self.db_session.close()
        return render_template('car_manage.html', cards=cards, message=message)


class htmlParkingSlots(BaseView):

    def get(self):
        slots = self.db_session.query(protuesDB.ParkingSlot).all()
        self.db_session.close()
        return render_template('parking_slots.html', slots=slots, message=None)
    
    def post(self):
        message = ""
        slot_number = request.form.get('slot_number')
        vehicle_type = request.form.get('vehicle_type')
        if not slot_number or not vehicle_type:
            message = "VUI LÒNG NHẬP ĐẦY ĐỦ THÔNG TIN!"
        else:
            existing = self.db_session.query(protuesDB.ParkingSlot).filter_by(slot_number=slot_number).first()
            if existing:
                message = "SỐ HIỆU SLOT ĐÃ TỒN TẠI!"
            else:
                try:
                    slot = protuesDB.ParkingSlot(slot_number=slot_number, vehicle_type=vehicle_type)
                    self.db_session.add(slot)
                    self.db_session.commit()
                    message = "TẠO SLOT THÀNH CÔNG!"
                except Exception as e:
                    self.db_session.rollback()
                    message = f"LỖI: {e}"
        slots = self.db_session.query(protuesDB.ParkingSlot).all()
        self.db_session.close()
        return render_template('parking_slots.html', slots=slots, message=message)


class htmlSettings(BaseView):
    """Trang cài đặt bãi xe"""
    
    def get(self):
        settings = protuesDB.get_all_settings()
        
        guest_cards = self.db_session.query(protuesDB.GuestCard).all()
        guest_cards_moto = sum(1 for c in guest_cards if c.vehicle_type == 'motorbike')
        guest_cards_car = sum(1 for c in guest_cards if c.vehicle_type == 'car')
        
        self.db_session.close()
        return render_template('settings.html', 
                               settings=settings, 
                               guest_cards_moto=guest_cards_moto,
                               guest_cards_car=guest_cards_car,
                               message=None)
    
    def post(self):
        message = ""
        action = request.form.get('action')
        
        if action == 'save':
            try:
                settings_to_update = {
                    'parking_name': request.form.get('parking_name'),
                    'parking_address': request.form.get('parking_address'),
                    'parking_phone': request.form.get('parking_phone'),
                    'parking_email': request.form.get('parking_email'),
                    'fee_motorbike': request.form.get('fee_motorbike'),
                    'fee_car': request.form.get('fee_car'),
                    'fee_motorbike_night': request.form.get('fee_motorbike_night'),
                    'fee_car_night': request.form.get('fee_car_night'),
                    'fee_motorbike_monthly': request.form.get('fee_motorbike_monthly'),
                    'fee_car_monthly': request.form.get('fee_car_monthly'),
                    'open_time': request.form.get('open_time'),
                    'close_time': request.form.get('close_time'),
                    'night_start': request.form.get('night_start'),
                    'night_end': request.form.get('night_end'),
                    'max_capacity_motorbike': request.form.get('max_capacity_motorbike'),
                    'max_capacity_car': request.form.get('max_capacity_car'),
                    'allow_guest_vehicles': 'true' if request.form.get('allow_guest_vehicles') else 'false',
                    'warning_temp_high': request.form.get('warning_temp_high'),
                    'warning_temp_low': request.form.get('warning_temp_low'),
                }
                
                for key, value in settings_to_update.items():
                    if value is not None:
                        protuesDB.set_setting(key, value)
                
                message = "Lưu cài đặt thành công!"
            except Exception as e:
                message = f"Lỗi khi lưu: {e}"
        
        settings = protuesDB.get_all_settings()
        guest_cards = self.db_session.query(protuesDB.GuestCard).all()
        guest_cards_moto = sum(1 for c in guest_cards if c.vehicle_type == 'motorbike')
        guest_cards_car = sum(1 for c in guest_cards if c.vehicle_type == 'car')
        
        self.db_session.close()
        return render_template('settings.html', 
                               settings=settings,
                               guest_cards_moto=guest_cards_moto,
                               guest_cards_car=guest_cards_car,
                               message=message)


gadget_bp.add_url_rule('/', 'htmlDashboard', htmlDashboard.as_view('htmlDashboard'))
gadget_bp.add_url_rule('/dashboard', 'htmlDashboard1', htmlDashboard.as_view('htmlDashboard1'))
gadget_bp.add_url_rule('/history', 'htmlHistory', htmlHistory.as_view('htmlHistory'))
gadget_bp.add_url_rule('/register', 'htmlRegister', htmlRegister.as_view('htmlRegister'))
gadget_bp.add_url_rule('/cards', 'htmlCardsManage', htmlCardsManage.as_view('htmlCardsManage'))
gadget_bp.add_url_rule('/slots', 'htmlParkingSlots', htmlParkingSlots.as_view('htmlParkingSlots'))
gadget_bp.add_url_rule('/settings', 'htmlSettings', htmlSettings.as_view('htmlSettings'))