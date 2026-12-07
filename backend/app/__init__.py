from apiflask import APIFlask
from flask_cors import CORS
from app.blueprints import animes_bp, mesures_bp


def create_app():
    app = APIFlask(__name__, title="API de recommandation d'Animes", version="1.0")
    CORS(app)

    app.config['SECRET_KEY'] = 'cle-secrete-sae-anime'

    app.register_blueprint(animes_bp)
    app.register_blueprint(mesures_bp)

    from app.blueprints.animes.routes import services_recommandation

    with app.app_context():
        for service in services_recommandation.values():
            if hasattr(service, "charger_si_besoin"):
                service.charger_si_besoin()

    @app.get('/')
    def home():
        return {"message": "API de recommandation d'Animes en ligne"}

    return app