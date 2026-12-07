from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
import os
from dotenv import load_dotenv
from urllib.parse import quote_plus

application = Flask(__name__)

load_dotenv() #automatically load environment variables from .env file

db_dic = {
    "db_user":"postgres",
    "db_password":os.environ.get('DB_PASSWORD'),
    "db_host":os.environ.get('DB_HOST'),
    "db_port":"5432",
    "db_name":"db_hotel"
}

# Check if RDS variables exist before building the PostgreSQL URL
if db_dic.get('db_password') and db_dic.get('db_host'):
    db_url = (
        f"postgresql://{db_dic['db_user']}:{quote_plus(db_dic['db_password'])}"
        f"@{db_dic['db_host']}:{db_dic.get('db_port', '5432')}/{db_dic['db_name']}"
    )
else:
    db_url = "sqlite:///travelodge.db"

application.config['SQLALCHEMY_DATABASE_URI'] = db_url



# application.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///hotel.db')  # Use the DATABASE_URL from .env or default to SQLite

application.config['SQLALCHEMY_DATABASE_URI'] = db_url  
application.config['SECRET_KEY'] = '@binary12345'


db = SQLAlchemy(application)
login_manager = LoginManager()
login_manager.init_app(application)
login_manager.login_view = 'login'

# view 
from app import view
from app import database

# initialize database
with application.app_context():
    db.create_all()
    database.seed_initial_rooms()







