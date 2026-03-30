
from flask import Blueprint, render_template, request, jsonify, abort, make_response
from flask.views import MethodView
import json
import datetime

import database as protuesDB

api_bp = Blueprint('api', __name__, 
                     url_prefix='/api',
                     template_folder='templates')

############################################
######       API SERVER             ####
############################################
class BaseView(MethodView):

    def __init__(self):
        """Khởi tạo controller"""
        self.db_session = protuesDB.get_session()


class getSlotEmpty(BaseView):

    def get(self):

        slots = self.db_session.query(protuesDB.ParkingSlot).all()
        empty_motorbike = sum(1 for s in slots if s.is_available and s.vehicle_type == 'motorbike')
        empty_car = sum(1 for s in slots if s.is_available and s.vehicle_type == 'car')
        return jsonify({
            'empty_motorbike': empty_motorbike,
            'empty_car': empty_car,
            'total_empty': empty_motorbike + empty_car
        })

    def post(self):

        data = request.json
        slot_id = data.get('slot_id')
        is_available = data.get('is_available')
        if slot_id is None or is_available is None:
            return jsonify({'error': 'Missing slot_id or is_available'}), 400
        slot = self.db_session.query(protuesDB.ParkingSlot).filter_by(slot_id=slot_id).first()
        if not slot:
            return jsonify({'error': 'Slot not found'}), 404
        slot.is_available = bool(is_available)
        self.db_session.commit()
        return jsonify({'message': 'Slot updated', 'slot_id': slot_id, 'is_available': slot.is_available})


class carSlot(BaseView):
    
    def get(self):
        available_only = request.args.get('available', type=bool)

        if available_only:
            slots = self.db_session.query(protuesDB.ParkingSlot).filter_by(is_available=True).all()
        else:
            slots = self.db_session.query(protuesDB.ParkingSlot).all()
        
        return jsonify([slot.to_dict() for slot in slots]), 200
    
    def post(self):
        data = request.get_json()
        if not data or 'slot_number' not in data or 'vehicle_type' not in data:
            return jsonify({"error": "THIEU TRUONG DU LIEU"}), 400
        
        new_slot = protuesDB.ParkingSlot(
            slot_number=data['slot_number'],
            vehicle_type=data['vehicle_type']
        )

        try:
            self.db_session.add(new_slot)
            self.db_session.commit()
            return jsonify(new_slot.to_dict()), 201
        except Exception as e:
            self.db_session.rollback()
            return jsonify({"error": str(e)}), 400


class cardInfo(BaseView):

    def get(self):
        cards = self.db_session.query(protuesDB.ParkingCard).all()
        return jsonify([{
            "id": c.card_id, 
            "uid": c.card_uid, 
            "status": c.status
        } for c in cards])

    def post(self):
        data = request.json
        new_card = protuesDB.ParkingCard(card_uid=data['card_uid'])
        self.db_session.add(new_card)
        self.db_session.commit()
        return jsonify({"message": "THE DA DUOC DANG KY"}), 201

    def put(self):
        data = request.json
        card_uid = data.get('card_uid')
        if not card_uid:
            return jsonify({"error": "THIEU card_uid"}), 400
        card = self.db_session.query(protuesDB.ParkingCard).filter_by(card_uid=card_uid).first()
        if not card:
            return jsonify({"error": "THE KHONG TIM THAY"}), 404
        try:
            if 'new_card_uid' in data:
                card.card_uid = data['new_card_uid']
            if 'status' in data:
                card.status = data['status']
            self.db_session.commit()
            return jsonify({"message": "THE DA DUOC CAP NHAT", "card": {
                "card_uid": card.card_uid,
                "status": card.status
            }}), 200
        except Exception as e:
            self.db_session.rollback()
            return jsonify({"error": str(e)}), 400
        finally:
            self.db_session.close()

    def delete(self):
        data = request.json
        card_uid = data.get('card_uid')
        if not card_uid:
            return jsonify({"error": "THIEU card_uid"}), 400
        card = self.db_session.query(protuesDB.ParkingCard).filter_by(card_uid=card_uid).first()
        if not card:
            return jsonify({"error": "THE KHONG TIM THAY"}), 404
        
        vehicle_using = self.db_session.query(protuesDB.RegisteredVehicle).filter_by(card_uid=card_uid).first()
        if vehicle_using:
            return jsonify({"error": "THE DANG DUOC SU DUNG BOI XE DANG KY. VUI LONG GO THE KHOI XE TRUOC KHI XOA."}), 400
        
        try:
            self.db_session.delete(card)
            self.db_session.commit()
            return jsonify({"message": "THE DA DUOC XOA"}), 200
        except Exception as e:
            self.db_session.rollback()
            return jsonify({"error": str(e)}), 400
        finally:
            self.db_session.close()


class GuestCardAPI(BaseView):
    """API quản lý thẻ xe vãng lai"""
    
    def get(self):
        """Lấy danh sách thẻ vãng lai"""
        vehicle_type = request.args.get('vehicle_type')
        available_only = request.args.get('available', 'false').lower() == 'true'
        
        try:
            query = self.db_session.query(protuesDB.GuestCard)
            if vehicle_type:
                query = query.filter_by(vehicle_type=vehicle_type)
            if available_only:
                query = query.filter_by(status='available')
            
            cards = query.all()
            return jsonify([card.to_dict() for card in cards]), 200
        except Exception as e:
            return jsonify({"error": str(e)}), 500
        finally:
            self.db_session.close()
    
    def post(self):
        """Khởi tạo thẻ vãng lai"""
        data = request.json or {}
        num_motorbike = data.get('num_motorbike', 10)
        num_car = data.get('num_car', 5)
        
        try:
            protuesDB.init_guest_cards(num_motorbike, num_car)
            return jsonify({
                "message": f"Da khoi tao {num_motorbike} the MVL va {num_car} the CML",
                "total": num_motorbike + num_car
            }), 201
        except Exception as e:
            return jsonify({"error": str(e)}), 500


class carCheckIn(BaseView):
    
    def _generate_guest_license_plate(self, card_uid, vehicle_type):
        """Tạo biển số giả lập cho xe vãng lai dựa trên card_uid"""
        timestamp = datetime.datetime.now().strftime("%H%M%S")
        if card_uid.startswith('CML') or vehicle_type == 'car':
            return f"CML-{timestamp}"
        else:
            return f"MVL-{timestamp}"
    
    def post(self):
        data = request.json
        card_uid = data.get('card_uid')
        vehicle_type = data.get('vehicle_type', 'motorbike')
        is_guest = data.get('is_guest', False)
        license_plate = ''
        print(f"Check-in request: card_uid={card_uid}, vehicle_type={vehicle_type}, is_guest={is_guest}")
        
        if is_guest:
            guest_card = self.db_session.query(protuesDB.GuestCard).filter_by(card_uid=card_uid).first()
            if not guest_card:
                return jsonify({"error": "THE VANG LAI KHONG TIM THAY"}), 404
            
            if guest_card.status == 'in_use':
                return jsonify({"error": "THE VANG LAI DANG DUOC SU DUNG"}), 400

            vehicle_type = guest_card.vehicle_type
            license_plate = self._generate_guest_license_plate(card_uid, vehicle_type)
            guest_card.status = 'in_use'
            self.db_session.commit()

        else:
            card = self.db_session.query(protuesDB.ParkingCard).filter_by(card_uid=card_uid, status='active').first()
            if not card:
                return jsonify({"error": "THE CU DAN KHONG HOP LE"}), 403
            
            registered_vehicle = self.db_session.query(protuesDB.RegisteredVehicle).filter_by(card_uid=card_uid).first()
            license_plate = registered_vehicle.license_plate if registered_vehicle else data.get('license_plate', 'UNKNOWN')
            if registered_vehicle:
                vehicle_type = registered_vehicle.vehicle_type

        existing_record = self.db_session.query(protuesDB.ParkingRecord).filter_by(
            card_uid=card_uid
        ).filter(protuesDB.ParkingRecord.exit_time == None).first()
        if existing_record:
            return jsonify({"error": "XE DA CHECK-IN, CHUA CHECK-OUT"}), 400

        slot = self.db_session.query(protuesDB.ParkingSlot).filter_by(
            is_available=True, 
            vehicle_type=vehicle_type
        ).first()
        if not slot:
            return jsonify({"error": f"HET CHO DAT XE {vehicle_type}"}), 400

        new_record = protuesDB.ParkingRecord(
            card_uid=card_uid,
            slot_id=slot.slot_id,
            license_plate=license_plate,
            entry_time=datetime.datetime.now()
        )
        slot.is_available = False
        
        try:
            self.db_session.add(new_record)
            self.db_session.commit()
            return jsonify({
                "message": "MOI XE VAO", 
                "slot": slot.slot_number,
                "card_uid": card_uid,
                "license_plate": license_plate,
                "vehicle_type": vehicle_type,
                "is_guest": is_guest
            }), 201
        except Exception as e:
            self.db_session.rollback()
            return jsonify({"error": str(e)}), 500


class carCheckOut(BaseView):
    
    def _calculate_overnight_fee(self, entry_time, exit_time, vehicle_type, fees):
        """
        Tính phí qua đêm nếu xe gửi qua ngày
        Qua đêm = xe vào ngày A, ra ngày B (B > A)
        """
        entry_date = entry_time.date()
        exit_date = exit_time.date()
        
        if exit_date > entry_date:
            nights = (exit_date - entry_date).days
            if vehicle_type == 'car':
                return nights * fees.get('car_night', 20000)
            else:
                return nights * fees.get('motorbike_night', 10000)
        return 0
    
    def post(self):
        data = request.json
        card_uid = data.get('card_uid')

        record = self.db_session.query(protuesDB.ParkingRecord).join(protuesDB.ParkingCard).filter(
            protuesDB.ParkingCard.card_uid == card_uid,
            protuesDB.ParkingRecord.exit_time == None
        ).first()

        if not record:
            return jsonify({"error": "KHONG TIM THAY XE VAO"}), 404

        fees = protuesDB.get_parking_fees()
        price_car = fees.get('car', 10000)
        price_moto = fees.get('motorbike', 5000)
        
        slot = self.db_session.query(protuesDB.ParkingSlot).get(record.slot_id)
        base_fee = price_car if slot.vehicle_type == 'car' else price_moto

        exit_time = datetime.datetime.now()
        overnight_fee = self._calculate_overnight_fee(
            record.entry_time, exit_time, slot.vehicle_type, fees
        )

        guest_card = self.db_session.query(protuesDB.GuestCard).filter_by(card_uid=card_uid).first()
        is_guest = guest_card is not None

        if guest_card:
            guest_card.status = 'available'

        total_fee = 0
        if is_guest:
            total_fee = int(base_fee) + int(overnight_fee)
            record.total_fee = total_fee
        else:
            record.total_fee = 0

        record.exit_time = exit_time
        slot.is_available = True

        self.db_session.commit()
        try:
            response_data = {
                "message": "Mời xe ra",
                "vehicle_type": slot.vehicle_type,
                "fee": total_fee,
                # "base_fee": base_fee,
                "entry_time": record.entry_time.strftime("%d/%m %H:%M:%S"),
                "exit_time": exit_time.strftime("%d/%m %H:%M:%S"),
                "is_guest": is_guest
            }
            if overnight_fee > 0:
                nights = (exit_time.date() - record.entry_time.date()).days
                response_data["overnight_fee"] = overnight_fee
                response_data["nights"] = nights
                response_data["message"] = f"Mời xe ra (Qua {nights} đêm)"

            print(f"Check-out: card_uid={card_uid}, vehicle_type={slot.vehicle_type}, fee={total_fee}, overnight_fee={overnight_fee}, is_guest={is_guest}")
            return jsonify(response_data), 200
        except Exception as e:
            self.db_session.rollback()
            return jsonify({"error": str(e)}), 500


class registerVehicle(BaseView):

    def post(self):
        data = request.json
        card_uid = data.get('card_uid')
        
        if card_uid:
            card = self.db_session.query(protuesDB.ParkingCard).filter_by(card_uid=card_uid, status='active').first()
            if not card:
                return jsonify({"error": "THE KHONG TIM THAY HOAC KHONG HOP LE"}), 404
            
            existing_vehicle = self.db_session.query(protuesDB.RegisteredVehicle).filter_by(card_uid=card_uid).first()
            if existing_vehicle:
                return jsonify({"error": "THE DA DUOC DANG KY"}), 400
        
        try:
            vehicle = protuesDB.RegisteredVehicle(
                owner_name=data['owner_name'],
                license_plate=data['license_plate'],
                vehicle_type=data['vehicle_type'],
                card_uid=card_uid
            )
            self.db_session.add(vehicle)
            self.db_session.commit()
            return jsonify({"message": "XE DA DUOC DANG KY", "vehicle": vehicle.to_dict()}), 201
        except Exception as e:
            self.db_session.rollback()
            return jsonify({"error": str(e)}), 400
        finally:
            self.db_session.close()


class getVehicles(BaseView):
    
    def get(self):
        vehicles = self.db_session.query(protuesDB.RegisteredVehicle).all()
        result = [v.to_dict() for v in vehicles]
        self.db_session.close()
        return jsonify(result)

    def delete(self):
        data = request.json
        vehicle_id = data.get('id')
        license_plate = data.get('license_plate')
        
        if vehicle_id:
            vehicle = self.db_session.query(protuesDB.RegisteredVehicle).filter_by(id=vehicle_id).first()
        elif license_plate:
            vehicle = self.db_session.query(protuesDB.RegisteredVehicle).filter_by(license_plate=license_plate).first()
        else:
            return jsonify({"error": "THIEU ID HOAC BIEN SO"}), 400
        
        if not vehicle:
            return jsonify({"error": "XE KHONG TIM THAY"}), 404
        try:
            self.db_session.delete(vehicle)
            self.db_session.commit()
            return jsonify({"message": "XE DA DUOC XOA"}), 200
        except Exception as e:
            self.db_session.rollback()
            return jsonify({"error": str(e)}), 400
        finally:
            self.db_session.close()

    def put(self):
        data = request.json
        vehicle_id = data.get('id')
        if not vehicle_id:
            return jsonify({"error": "THIEU ID XE"}), 400
        vehicle = self.db_session.query(protuesDB.RegisteredVehicle).filter_by(id=vehicle_id).first()
        if not vehicle:
            return jsonify({"error": "XE KHONG TIM THAY"}), 404
        try:
            if 'owner_name' in data:
                vehicle.owner_name = data['owner_name']
            if 'license_plate' in data:
                vehicle.license_plate = data['license_plate']
            if 'vehicle_type' in data:
                vehicle.vehicle_type = data['vehicle_type']
            if 'card_uid' in data:
                new_card_uid = data['card_uid'] if data['card_uid'] else None
                if new_card_uid:
                    card = self.db_session.query(protuesDB.ParkingCard).filter_by(card_uid=new_card_uid).first()
                    if not card:
                        return jsonify({"error": "THE KHONG TIM THAY HOAC KHONG HOP LE"}), 404
                    existing = self.db_session.query(protuesDB.RegisteredVehicle).filter(
                        protuesDB.RegisteredVehicle.card_uid == new_card_uid,
                        protuesDB.RegisteredVehicle.id != vehicle_id
                    ).first()
                    if existing:
                        return jsonify({"error": "THE DA DUOC DANG KY"}), 400
                vehicle.card_uid = new_card_uid
            self.db_session.commit()
            return jsonify({"message": "XE DA DUOC CAP NHAT", "vehicle": vehicle.to_dict()}), 200
        except Exception as e:
            self.db_session.rollback()
            return jsonify({"error": str(e)}), 400
        finally:
            self.db_session.close()


class getParkedVehicles(BaseView):
    """Lấy danh sách xe đang đỗ trong bãi (đã check-in, chưa check-out)"""
    
    def _is_guest_vehicle(self, license_plate):
        """Kiểm tra xe vãng lai dựa trên biển số"""
        if license_plate:
            return license_plate.startswith('MVL-') or license_plate.startswith('CML-')
        return False
    
    def get(self):
        try:
            records = self.db_session.query(protuesDB.ParkingRecord).filter(
                protuesDB.ParkingRecord.exit_time == None
            ).all()
            
            parked_list = {}
            for record in records:
                slot = self.db_session.query(protuesDB.ParkingSlot).filter_by(
                    slot_id=record.slot_id
                ).first()
                
                registered = self.db_session.query(protuesDB.RegisteredVehicle).filter_by(
                    card_uid=record.card_uid
                ).first()
                
                vehicle_type = slot.vehicle_type if slot else 'unknown'
                is_guest = self._is_guest_vehicle(record.license_plate)
                
                if is_guest:
                    owner_name = 'Xe vãng lai'
                else:
                    owner_name = registered.owner_name if registered else 'Unknown'
                
                parked_list[record.card_uid] = {
                    'card_uid': record.card_uid,
                    'type': vehicle_type,
                    'owner': owner_name,
                    'license': record.license_plate,
                    'slot': slot.slot_number if slot else 'N/A',
                    'time_in': record.entry_time.strftime("%d/%m %H:%M:%S") if record.entry_time else '',
                    'is_guest': is_guest
                }
            
            return jsonify(parked_list), 200
        except Exception as e:
            return jsonify({"error": str(e)}), 500
        finally:
            self.db_session.close()


class ParkingSettingsAPI(BaseView):
    """API quản lý cài đặt bãi xe"""
    
    def get(self):
        """Lấy tất cả cài đặt hoặc cài đặt theo key"""
        key = request.args.get('key')
        
        try:
            if key:
                value = protuesDB.get_setting(key)
                if value is not None:
                    return jsonify({"key": key, "value": value}), 200
                return jsonify({"error": "KHONG TIM THAY CAI DAT"}), 404
            else:
                settings = protuesDB.get_all_settings()
                return jsonify(settings), 200
        except Exception as e:
            return jsonify({"error": str(e)}), 500
    
    def post(self):
        """Khởi tạo cài đặt mặc định"""
        try:
            protuesDB.init_parking_settings()
            return jsonify({"message": "CAI DAT DA DUOC KHOI TAO"}), 201
        except Exception as e:
            return jsonify({"error": str(e)}), 500
    
    def put(self):
        """Cập nhật cài đặt"""
        data = request.json
        if not data:
            return jsonify({"error": "KHONG CO DU LIEU"}), 400
        
        try:
            updated = []
            for key, value in data.items():
                if protuesDB.set_setting(key, value):
                    updated.append(key)
            return jsonify({
                "message": "CAI DAT DA DUOC CAP NHAT",
                "updated_keys": updated
            }), 200
        except Exception as e:
            return jsonify({"error": str(e)}), 500


class ParkingFeesAPI(BaseView):
    """API lấy bảng phí gửi xe"""
    
    def get(self):
        try:
            fees = protuesDB.get_parking_fees()
            return jsonify(fees), 200
        except Exception as e:
            return jsonify({"error": str(e)}), 500


class ParkingInfoAPI(BaseView):
    """API lấy thông tin bãi xe"""
    
    def get(self):
        try:
            info = protuesDB.get_parking_info()
            return jsonify(info), 200
        except Exception as e:
            return jsonify({"error": str(e)}), 500


api_bp.add_url_rule('/vehicles/slots', 'apiSlot', carSlot.as_view('apiSlot'))
api_bp.add_url_rule('/vehicles/cards', 'apiCard', cardInfo.as_view('apiCard'))
api_bp.add_url_rule('/vehicles/check_in', 'apiCheckIn', carCheckIn.as_view('apiCheckIn'))
api_bp.add_url_rule('/vehicles/check_out', 'apiCheckOut', carCheckOut.as_view('apiCheckOut'))
api_bp.add_url_rule('/vehicles/register', 'registerVehicle', registerVehicle.as_view('registerVehicle'))
api_bp.add_url_rule('/vehicles/get', 'getVehicles', getVehicles.as_view('getVehicles'))
api_bp.add_url_rule('/vehicles/slotempty', 'getSlotEmpty', getSlotEmpty.as_view('getSlotEmpty'))
api_bp.add_url_rule('/vehicles/parked', 'getParkedVehicles', getParkedVehicles.as_view('getParkedVehicles'))
api_bp.add_url_rule('/vehicles/guest_cards', 'guestCards', GuestCardAPI.as_view('guestCards'))
api_bp.add_url_rule('/settings', 'parkingSettings', ParkingSettingsAPI.as_view('parkingSettings'))
api_bp.add_url_rule('/settings/fees', 'parkingFees', ParkingFeesAPI.as_view('parkingFees'))
api_bp.add_url_rule('/settings/info', 'parkingInfo', ParkingInfoAPI.as_view('parkingInfo'))