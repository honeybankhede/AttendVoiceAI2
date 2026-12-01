
from flask import Flask, jsonify, render_template
from sqlalchemy import text

from config import Config
from extensions import db, login_manager


def create_app():

    app = Flask(__name__)
    app.config.from_object(Config)

    # Initialize database and login manager
    db.init_app(app)
    login_manager.init_app(app)

    # Load logged-in user
    @login_manager.user_loader
    def load_user(user_id):
        from models import User

        try:
            return db.session.get(User, int(user_id))
        except (ValueError, TypeError):
            return None

    # Handle unauthorized requests
    @login_manager.unauthorized_handler
    def unauthorized():
        return jsonify({
            "status": "error",
            "message": "Authentication required."
        }), 401

    # Register authentication routes
    from auth_routes import auth_bp
    app.register_blueprint(
        auth_bp,
        url_prefix="/api/auth"
    )

    # Register student routes
    from student_routes import student_bp
    app.register_blueprint(
        student_bp,
        url_prefix="/api/students"
    )

    # Dashboard route
    @app.route("/dashboard/student/<int:student_id>")
    def student_dashboard(student_id):
        return render_template(
            "student_dashboard.html",
            student_id=student_id
        )

    # Home route
    @app.route("/")
    def home():
        return jsonify({
            "application": "AttendVoice AI",
            "tagline": "Speak. Identify. Mark. Track.",
            "status": "Backend Running"
        })

    # Health check
    @app.route("/health")
    def health():
        return jsonify({
            "status": "healthy",
            "application": "AttendVoice AI"
        })

    # Database connection check
    @app.route("/db-check")
    def database_check():
        try:
            with db.engine.connect() as connection:
                connection.execute(text("SELECT 1"))

            return jsonify({
                "status": "success",
                "database": "Connected",
                "database_name": "attendvoice_db"
            })

        except Exception:
            app.logger.exception("Database connection failed")

            return jsonify({
                "status": "error",
                "message": "Database connection failed."
            }), 500

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
