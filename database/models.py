"""
Модели и репозитории для Supabase.
"""
from datetime import datetime
from flask_login import UserMixin

from database.connection import get_supabase


# --- User (для Flask-Login) ---

class User(UserMixin):
    """Модель пользователя (адаптер для Supabase + Flask-Login)."""
    ROLES = [
        'admin',
        'Начальник склада',
        'Логист',
        'Менеджер по продажам',
        'Приёмщик товара'
    ]

    def __init__(self, id, login, password, role, created_at=None):
        self.id = int(id) if id else None
        self.login = login
        self.password = password
        self.role = role
        self.created_at = created_at

    def check_password(self, password):
        return self.password == password

    @property
    def is_admin(self):
        return self.role == 'admin'

    def __repr__(self):
        return f'<User {self.login}>'


def _user_from_row(row):
    """Создаёт User из строки Supabase."""
    if not row:
        return None
    return User(
        id=row.get('id'),
        login=row.get('login'),
        password=row.get('password', ''),
        role=row.get('role', 'Менеджер по продажам'),
        created_at=row.get('created_at')
    )


def get_user_by_id(user_id):
    """Загружает пользователя по id (для Flask-Login)."""
    try:
        supabase = get_supabase()
        r = supabase.table('users').select('*').eq('id', int(user_id)).limit(1).execute()
        return _user_from_row(r.data[0]) if r.data and len(r.data) > 0 else None
    except Exception as e:
        if '204' in str(e) or 'Missing response' in str(e):
            return None
        raise


def get_user_by_login(login):
    """Загружает пользователя по логину. Обрабатывает 204 (пользователь не найден)."""
    try:
        supabase = get_supabase()
        r = supabase.table('users').select('*').eq('login', login).limit(1).execute()
        return _user_from_row(r.data[0]) if r.data and len(r.data) > 0 else None
    except Exception as e:
        if '204' in str(e) or 'Missing response' in str(e):
            return None
        raise


def create_user(login, password, role):
    """Создаёт пользователя (пароль хранится в открытом виде)."""
    supabase = get_supabase()
    data = {'login': login, 'password': password, 'role': role}
    r = supabase.table('users').insert(data).execute()
    if r.data and len(r.data) > 0:
        return _user_from_row(r.data[0])
    return None


def get_users_except_admin():
    """Список пользователей кроме admin."""
    supabase = get_supabase()
    r = supabase.table('users').select('*').neq('role', 'admin').order('login').execute()
    return [_user_from_row(row) for row in (r.data or [])]


def user_exists(login):
    """Проверяет, существует ли пользователь с таким логином."""
    return get_user_by_login(login) is not None


# --- WarehouseMapCell ---

class WarehouseMapCell:
    def __init__(self, id, row, col, robot_id=None, robot_info=None, cell_type='empty', created_at=None):
        self.id = id
        self.row = row
        self.col = col
        self.robot_id = robot_id
        self.robot_info = robot_info
        self.cell_type = cell_type
        self.created_at = created_at


def get_warehouse_map_cells():
    """Все ячейки карты склада, отсортированные по row, col."""
    supabase = get_supabase()
    r = supabase.table('warehouse_map_cells').select('*').order('row').order('col').execute()
    return [
        WarehouseMapCell(
            id=row.get('id'),
            row=row.get('row', 0),
            col=row.get('col', 0),
            robot_id=row.get('robot_id'),
            robot_info=row.get('robot_info'),
            cell_type=row.get('cell_type', 'empty'),
            created_at=row.get('created_at')
        )
        for row in (r.data or [])
    ]


def init_warehouse_map():
    """Создаёт начальные данные карты склада, если пусто."""
    cells = get_warehouse_map_cells()
    if cells:
        return
    supabase = get_supabase()
    from datetime import datetime
    initial = []
    for r in range(6):
        for c in range(8):
            cell_type = 'empty'
            robot_id = None
            robot_info = None
            if (r, c) in [(1, 2), (3, 5), (4, 1)]:
                cell_type = 'robot'
                robot_id = f'R{r*10+c}'
                robot_info = 'Заряд 87%' if (r, c) == (1, 2) else ('В работе' if (r, c) == (3, 5) else 'Свободен')
            elif (r, c) in [(2, 3), (2, 4), (4, 4)]:
                cell_type = 'shelf'
                robot_info = 'Стеллаж A'
            elif (r, c) == (0, 7):
                cell_type = 'obstacle'
                robot_info = 'Стена'
            initial.append({'row': r, 'col': c, 'robot_id': robot_id, 'robot_info': robot_info, 'cell_type': cell_type})
    supabase.table('warehouse_map_cells').insert(initial).execute()


# --- Receipt ---

class Receipt:
    def __init__(self, id, product_name, quantity, supplier=None, receipt_date=None, notes=None):
        self.id = id
        self.product_name = product_name
        self.quantity = quantity
        self.supplier = supplier
        self.receipt_date = receipt_date
        self.notes = notes


def get_receipts(limit=50):
    """Поступления, отсортированные по дате (новые первые)."""
    supabase = get_supabase()
    r = supabase.table('receipts').select('*').order('receipt_date', desc=True).limit(limit).execute()
    return [
        Receipt(
            id=row.get('id'),
            product_name=row.get('product_name'),
            quantity=row.get('quantity', 1),
            supplier=row.get('supplier'),
            receipt_date=row.get('receipt_date'),
            notes=row.get('notes')
        )
        for row in (r.data or [])
    ]


def init_receipts():
    """Начальные поступления, если таблица пуста."""
    receipts = get_receipts(limit=1)
    if receipts:
        return
    supabase = get_supabase()
    from datetime import datetime, timedelta
    initial = [
        {'product_name': 'Роутер Wi-Fi', 'quantity': 25, 'supplier': 'ООО Технопарк'},
        {'product_name': 'Кабель UTP 5e', 'quantity': 500, 'supplier': 'Кабельная компания'},
        {'product_name': 'Маршрутизатор', 'quantity': 15, 'supplier': 'ООО Сеть'},
        {'product_name': 'Патч-панель 24п', 'quantity': 10, 'supplier': 'ООО Технопарк'},
        {'product_name': 'Кросс-панель', 'quantity': 8, 'supplier': 'Кабельная компания'},
    ]
    for i, item in enumerate(initial):
        item['receipt_date'] = (datetime.now() - timedelta(days=i)).isoformat()
    supabase.table('receipts').insert(initial).execute()


# --- AIPrognoz ---

class AIPrognoz:
    def __init__(self, id, prognoz_text, created_at=None):
        self.id = id
        self.prognoz_text = prognoz_text
        self.created_at = created_at


def get_ai_prognozy(limit=20):
    """ИИ-прогнозы, новые первые."""
    supabase = get_supabase()
    r = supabase.table('ai_prognoz').select('*').order('created_at', desc=True).limit(limit).execute()
    return [
        AIPrognoz(
            id=row.get('id'),
            prognoz_text=row.get('prognoz_text'),
            created_at=row.get('created_at')
        )
        for row in (r.data or [])
    ]


def insert_ai_prognoz(prognoz_text):
    """Добавляет новый ИИ-прогноз."""
    supabase = get_supabase()
    r = supabase.table('ai_prognoz').insert({'prognoz_text': prognoz_text}).execute()
    if r.data and len(r.data) > 0:
        row = r.data[0]
        return AIPrognoz(id=row.get('id'), prognoz_text=row.get('prognoz_text'), created_at=row.get('created_at'))
    return None


# --- RobotData ---

def insert_robot_data(robot_id, timestamp, zone, row, shelf, scan_results, battery_level=None, next_checkpoint=None):
    """
    Добавляет данные сканирования от робота в БД.
    scan_results — список dict или JSON-строка.
    """
    import json
    supabase = get_supabase()
    scan_str = json.dumps(scan_results, ensure_ascii=False) if isinstance(scan_results, (list, dict)) else str(scan_results)
    data = {
        'robot_id': robot_id,
        'timestamp': timestamp,
        'zone': zone,
        'row': row,
        'shelf': shelf,
        'scan_results': scan_str,
        'battery_level': battery_level,
        'next_checkpoint': next_checkpoint
    }
    r = supabase.table('robot_data').insert(data).execute()
    return r.data[0] if r.data and len(r.data) > 0 else None
