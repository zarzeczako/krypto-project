from flask import Blueprint, jsonify, request, render_template, send_file
from .models import db, Cryptocurrency, CryptoPrice, Event
from flask_jwt_extended import create_access_token, jwt_required
import os
from datetime import timedelta
from datetime import datetime
from flask import current_app
from sqlalchemy import and_
from sqlalchemy import text
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from .models import User
from .utils import (
    import_events_from_json,
    import_events_from_xml,
    export_events_to_json,
    export_events_to_xml,
    import_cryptos_from_json,
    import_cryptos_from_xml,
    add_event_to_db
)

api = Blueprint("api", __name__)

@api.route("/ping", methods=["GET"])
def ping():
    return jsonify({"message": "API dziala!"})

@api.route("/cryptos", methods=["GET"])
def get_cryptos():
    cryptos = Cryptocurrency.query.all()
    return jsonify([{"id": c.id, "name": c.name} for c in cryptos])

@api.route("/events", methods=["GET"])
def get_events():
    events = Event.query.all()
    return jsonify([{
        "id": e.id,
        "title": e.title,
        "category": e.category,
        "date": e.date.isoformat()
    } for e in events])

@api.route("/import", methods=["POST"])
def import_data():
    btc_csv_path = os.path.join(os.path.dirname(__file__), "../data/btc-usd-max.csv")
    events_json_path = os.path.join(os.path.dirname(__file__), "../data/events.json")

    try:
        
        import_events_from_json(events_json_path)
        return jsonify({"message": "Import zakończony sukcesem."}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@api.route("/import/xml", methods=["POST"])
def import_xml():
    xml_path = os.path.join(os.path.dirname(__file__), "../data/events.xml")
    try:
        import_events_from_xml(xml_path)
        return jsonify({"message": "Import z XML zakończony sukcesem."}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@api.route("/export/json", methods=["GET"])
def export_json():
    filepath = os.path.join(os.path.dirname(__file__), "../data/exported_events.json")
    export_events_to_json(filepath)
    return send_file(filepath, as_attachment=True)

@api.route("/export/xml", methods=["GET"])
def export_xml():
    filepath = os.path.join(os.path.dirname(__file__), "../data/exported_events.xml")
    export_events_to_xml(filepath)
    return send_file(filepath, as_attachment=True)

@api.route("/export/db", methods=["GET"])
def export_db():
    db_path = os.path.join(os.path.dirname(__file__), "../data/database.db")
    return send_file(db_path, as_attachment=True)

@api.route("/import/db", methods=["POST"])
def import_db():
    if 'file' not in request.files:
        return jsonify({"error": "Brak pliku w żądaniu"}), 400
    file = request.files['file']
    db_path = os.path.join(os.path.dirname(__file__), "../data/database.db")
    file.save(db_path)
    return jsonify({"message": "Import bazy zakończony sukcesem."}), 200

@api.route("/impact-analysis", methods=["GET"])
def impact_analysis():
    results = []
    bitcoin = Cryptocurrency.query.filter_by(name="Bitcoin").first()

    if not bitcoin:
        return jsonify({"error": "Bitcoin not found in database."}), 404

    events = Event.query.order_by(Event.date).all()

    for event in events:
        results.append({
            "event": event.title,
            "category": event.category,
            "date": event.date.isoformat()
        })

    return jsonify(results)

@api.route("/frontend", methods=["GET"])
def show_impact_table():
    return render_template("impact.html")

@api.route("/test-isolation", methods=["POST"])
def test_isolation():
    try:
        with db.engine.connect().execution_options(isolation_level="SERIALIZABLE") as connection:
            trans = connection.begin()

            connection.execute(text("""
                INSERT INTO event (title, category, date)
                VALUES ('Test izolacji', 'test', '2025-01-01')
            """))

            trans.commit()

        return jsonify({"message": "Zapis z SERIALIZABLE zakończony sukcesem."})

    except Exception as e:
        return jsonify({"error": str(e)}), 500
@api.route("/register", methods=["POST"])
def register():
    data = request.get_json()
    username = data.get("username", "").strip()
    password = data.get("password", "").strip()

    if not username or not password:
        return jsonify({"error": "Brak nazwy użytkownika lub hasła"}), 400

    if User.query.filter_by(username=username).first():
        return jsonify({"error": "Użytkownik już istnieje"}), 400

    user = User(username=username)
    user.set_password(password)


    db.session.add(user)
    db.session.commit()

    return jsonify({"message": "Użytkownik zarejestrowany"}), 201


# ✅ LOGOWANIE i token
@api.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    username = data.get("username", "").strip()
    password = data.get("password", "").strip()

    if not username or not password:
        return jsonify({"error": "Brak nazwy użytkownika lub hasła"}), 400

    user = User.query.filter_by(username=username).first()

    if not user or not user.check_password(password):
        return jsonify({"error": "Nieprawidłowe dane logowania"}), 401

    access_token = create_access_token(identity=user.username)
    return jsonify({"access_token": access_token}), 200

# ✅ PRZYKŁADOWA OCHRONIONA TRASA
@api.route("/protected", methods=["GET"])
@jwt_required()
def protected():
    current_user = get_jwt_identity()
    return jsonify({"message": f"Witaj, {current_user}! To jest chroniona trasa."})

@api.route("/import/cryptos/json", methods=["POST"])
def import_cryptos_json():
    filepath = os.path.join(os.path.dirname(__file__), "../data/cryptos.json")
    try:
        import_cryptos_from_json(filepath)
        return jsonify({"message": "Import kryptowalut z JSON zakończony sukcesem."}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@api.route("/import/cryptos/xml", methods=["POST"])
def import_cryptos_xml():
    filepath = os.path.join(os.path.dirname(__file__), "../data/cryptos.xml")
    try:
        import_cryptos_from_xml(filepath)
        return jsonify({"message": "Import kryptowalut z XML zakończony sukcesem."}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    
@api.route("/auth", methods=["GET"])
def auth_page():
    return render_template("auth.html")

@api.route("/dashboard", methods=["GET"])
def dashboard():
    return render_template("dashboard.html")

@api.route("/dbinfo", methods=["GET"])
def dbinfo():
    cryptos = Cryptocurrency.query.count()
    prices = CryptoPrice.query.count()
    events = Event.query.count()
    return jsonify({
        "cryptos": cryptos,
        "prices": prices,
        "events": events
    })
@api.route("/analysis")
def analysis():
    return render_template("analysis.html")
@api.route("/api/analysis", methods=["POST"])
def analyze_events():
    data = request.get_json()
    crypto_names = data.get("cryptos", [])
    event_ids = data.get("events", [])

    response = {
        "labels": [],
        "datasets": []
    }

    selected_events = Event.query.filter(Event.id.in_(event_ids)).all()
    for event in selected_events:
        event_date = event.date
        event_label = f"{event.date} – {event.title}"

        date_range = [event_date + timedelta(days=i) for i in range(-20, 21)]

        if not response["labels"]:
            response["labels"] = [d.strftime("%Y-%m-%d") for d in date_range]

        for crypto_name in crypto_names:
            crypto = Cryptocurrency.query.filter_by(name=crypto_name).first()
            if not crypto:
                continue

            prices = CryptoPrice.query.filter(
                and_(
                    CryptoPrice.crypto_id == crypto.id,
                    CryptoPrice.date >= date_range[0],
                    CryptoPrice.date <= date_range[-1]
                )
            ).order_by(CryptoPrice.date).all()

            date_price_map = {p.date.strftime("%Y-%m-%d"): p.price_usd for p in prices}
            data_points = [date_price_map.get(d.strftime("%Y-%m-%d"), None) for d in date_range]

            response["datasets"].append({
                "label": f"{crypto.name} – {event_label}",
                "data": data_points,
                "fill": False
            })

    return jsonify(response)
@api.route("/api/cryptos", methods=["GET"])
def api_get_cryptos():
    cryptos = Cryptocurrency.query.all()
    return jsonify([{"id": c.id, "name": c.name} for c in cryptos])

@api.route("/api/events", methods=["GET"])
def api_get_events():
    events = Event.query.order_by(Event.date).all()
    return jsonify([{"id": e.id, "title": e.title, "date": e.date.isoformat(), "category":e.category} for e in events])

@api.route("/api/add-event", methods=["POST"])
def api_add_event():
    data = request.get_json()
    try:
        event = add_event_to_db(
            title=data.get("title"),
            category=data.get("category"),
            date_str=data.get("date")
        )
        return jsonify({"message": "Dodano wydarzenie.", "id": event.id})
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Błąd serwera: " + str(e)}), 500
