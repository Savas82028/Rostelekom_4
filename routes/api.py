"""
API для приёма данных от роботов склада. Сохраняет в Supabase (robot_data).
"""
from flask import Blueprint, request, jsonify
from database.models import insert_robot_data

api_bp = Blueprint('api', __name__)


@api_bp.route('/robots/data', methods=['POST'])
def robots_data():
    """
    Принимает данные от эмулятора робота и сохраняет в БД.
    Ожидаемый JSON:
    {
        "robot_id": "RB-001",
        "timestamp": "2024-01-15T12:00:00Z",
        "location": {"zone": "A", "row": 1, "shelf": 5},
        "scan_results": [...],
        "battery_level": 95.5,
        "next_checkpoint": "A-2-5"
    }
    """
    data = request.get_json()
    if not data:
        return jsonify({'error': 'JSON required'}), 400

    robot_id = data.get('robot_id')
    timestamp = data.get('timestamp')
    location = data.get('location', {})
    scan_results = data.get('scan_results', [])
    battery_level = data.get('battery_level')
    next_checkpoint = data.get('next_checkpoint')

    if not robot_id or not timestamp:
        return jsonify({'error': 'robot_id and timestamp required'}), 400

    zone = location.get('zone', 'A')
    row = location.get('row', 1)
    shelf = location.get('shelf', 1)

    try:
        insert_robot_data(
            robot_id=robot_id,
            timestamp=timestamp,
            zone=str(zone),
            row=int(row),
            shelf=int(shelf),
            scan_results=scan_results,
            battery_level=float(battery_level) if battery_level is not None else None,
            next_checkpoint=next_checkpoint
        )
        return jsonify({'status': 'ok', 'robot_id': robot_id}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
