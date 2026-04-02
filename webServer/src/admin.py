from flask import Blueprint, current_app, render_template, request, jsonify, abort, make_response, session
from flask.views import MethodView
import json
import datetime

import database as protuesDB
import utilize

admin_bp = Blueprint('admin', __name__, 
                     url_prefix='/admin',
                     template_folder='templates')


class BaseView(MethodView):

    def __init__(self):
        """Khởi tạo controller"""
        self.db_session = protuesDB.get_session()


class carHistory(BaseView):
    
    def get(self):
        
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 25, type=int)

        q_pr = self.db_session.query(protuesDB.ParkingRecord)
        q = q_pr.order_by(protuesDB.ParkingRecord.entry_time.desc())
        q = q.offset((page - 1) * limit)
        q = q.limit(limit)
        records = q.all()
        
        total_items = q_pr.count()

        data = []
        for r in records:
            data.append({
                # 'id': r.id,
                'card_uid': r.card_uid,
                'license_plate': r.license_plate,
                'entry_time': utilize.formatLocalDateTime(r.entry_time) if r.entry_time else None,
                'exit_time': utilize.formatLocalDateTime(r.exit_time) if r.exit_time else None,
                'total_fee': utilize.formatCurrency(r.total_fee) if r.total_fee else '0 VND',
                'total_items': total_items,
            })

        jsondata = json.JSONEncoder().encode({
            'history': data,
            'total_items': total_items,
        })

        self.db_session.close()
        return jsondata


admin_bp.add_url_rule('/history', 'carHistory', carHistory.as_view('carHistory'))