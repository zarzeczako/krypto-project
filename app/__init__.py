from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
import os

db = SQLAlchemy()
jwt = JWTManager()

def create_app():
    base_dir = os.path.abspath(os.path.dirname(__file__))
    template_dir = os.path.join(base_dir, "..", "templates")

    app = Flask(__name__, template_folder=template_dir)

    app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root@localhost/kryptodb'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['JWT_SECRET_KEY'] = 'tajnyklucz123'


    app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
        "isolation_level": "SERIALIZABLE"
    }

    db.init_app(app)
    jwt.init_app(app)

    from .routes import api
    app.register_blueprint(api)

    with app.app_context():
        db.create_all()
        from .models import Event, CryptoPrice, Cryptocurrency
        # db.session.query(Event).delete()
        # db.session.query(CryptoPrice).delete()
        # db.session.query(Cryptocurrency).delete()
        db.session.commit()
    return app
