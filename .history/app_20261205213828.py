from flask import Flask, request, jsonify
from models import db, User, Ad
from flask_httpauth import HTTPBasicAuth
from werkzeug.security import check_password_hash

app = Flask(__name__)
# Настройка БД (файл app.db появится в папке)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///app.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
auth = HTTPBasicAuth()

# --- АВТОРИЗАЦИЯ (Задание 2) ---
@auth.verify_password
def verify_password(email, password):
    user = User.query.filter_by(email=email).first()
    if user and user.check_password(password):
        return user
    return None

# Вспомогательный роут для регистрации (чтобы было кому создавать объявления)
@app.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    if not data or not data.get('email') or not data.get('password'):
        return jsonify({"message": "Missing email or password"}), 400
    if User.query.filter_by(email=data['email']).first():
        return jsonify({"message": "User already exists"}), 400
    
    user = User(email=data['email'])
    user.set_password(data['password'])
    db.session.add(user)
    db.session.commit()
    return jsonify({"message": "User created"}), 201

# --- CRUD ОБЪЯВЛЕНИЙ (Задание 1) ---

# 1. Создание объявления (POST)
@app.route('/ads', methods=['POST'])
@auth.login_required
def create_ad():
    data = request.get_json()
    if not data or not data.get('title'):
        return jsonify({"message": "Title is required"}), 400
    
    new_ad = Ad(
        title=data['title'],
        description=data.get('description', ''),
        user_id=auth.current_user().id  # Владелец - текущий юзер
    )
    db.session.add(new_ad)
    db.session.commit()
    return jsonify(new_ad.to_dict()), 201

# 2. Получение объявления (GET)
# Сделаем получение по ID
@app.route('/ads/<int:ad_id>', methods=['GET'])
def get_ad(ad_id):
    ad = Ad.query.get(ad_id)
    if not ad:
        return jsonify({"message": "Ad not found"}), 404
    return jsonify(ad.to_dict())

# 3. Удаление объявления (DELETE)
@app.route('/ads/<int:ad_id>', methods=['DELETE'])
@auth.login_required
def delete_ad(ad_id):
    ad = Ad.query.get(ad_id)
    if not ad:
        return jsonify({"message": "Ad not found"}), 404
    
    # Проверка прав: удалять может только владелец
    if ad.user_id != auth.current_user().id:
        return jsonify({"message": "You are not the owner of this ad"}), 403
    
    db.session.delete(ad)
    db.session.commit()
    return jsonify({"message": "Ad deleted"}), 200

# 4. Редактирование объявления (PUT/PATCH)
@app.route('/ads/<int:ad_id>', methods=['PUT'])
@auth.login_required
def edit_ad(ad_id):
    ad = Ad.query.get(ad_id)
    if not ad:
        return jsonify({"message": "Ad not found"}), 404
    
    # Проверка прав: редактировать может только владелец
    if ad.user_id != auth.current_user().id:
        return jsonify({"message": "You are not the owner of this ad"}), 403
    
    data = request.get_json()
    ad.title = data.get('title', ad.title)
    ad.description = data.get('description', ad.description)
    
    db.session.commit()
    return jsonify(ad.to_dict())

# Инициализация БД при первом запуске
with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True)
    