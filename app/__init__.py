from flask import Flask


def create_app():

    app = Flask(__name__)

    # Secret key is required for Flask sessions/flash messages.
    # This is only for the local assignment application.
    app.config["SECRET_KEY"] = "consultbae-local-dev-key-change-later"

    # Maximum upload size: 25 MB
    app.config["MAX_CONTENT_LENGTH"] = 25 * 1024 * 1024

    # Register application routes
    from app.routes import main

    app.register_blueprint(main)

    return app