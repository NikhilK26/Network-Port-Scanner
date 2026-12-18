from flask_login import LoginManager
from flask import Flask, app
from flask_sqlalchemy import SQLAlchemy
from config import Config

db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = "main.login"

from app.models.user import User

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

def create_app():
    app = Flask(__name__)

    app.config.from_object(Config)

    db.init_app(app)

    login_manager.init_app(app)

    from app.routes.main import main
    app.register_blueprint(main)

    from app.models.scan import Scan
    from app.models.user import User

    with app.app_context():
      db.create_all()

    return app
