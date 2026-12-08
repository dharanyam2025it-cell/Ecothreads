import os
from flask import Flask, render_template, send_from_directory
from config import Config
from models.db import get_db

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Ensure upload directory exists
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    # Register Blueprints
    from routes.auth import auth_bp
    from routes.user import user_bp
    from routes.recycler import recycler_bp
    from routes.admin import admin_bp
    from routes.api import api_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(recycler_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(api_bp)

    # Serve uploaded images
    @app.route('/uploads/<filename>')
    def uploaded_file(filename):
        return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

    # Root landing page
    @app.route('/')
    def index():
        return render_template('index.html')

    # Close DB connection at teardown
    @app.teardown_appcontext
    def close_db(error):
        from flask import g
        db_client = g.pop('db_client', None)
        if db_client is not None:
            db_client.close()

    return app

app = create_app()

if __name__ == '__main__':
    print("[+] Starting EcoThreads Flask Server on http://127.0.0.1:5000 ...")
    app.run(host='0.0.0.0', port=5000, debug=True)
