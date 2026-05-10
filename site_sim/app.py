"""Flask application for Papers with Code mock site."""

import click
from flask import Flask

from models import db
from routes import main_bp
import seed_data

app = Flask(__name__)

# Configuration
app.config['SECRET_KEY'] = 'paperswithcode-mock-secret-key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///paperswithcode.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize extensions
db.init_app(app)

# Register blueprints
app.register_blueprint(main_bp)


@app.before_request
def create_tables():
    """Create all database tables on first request."""
    db.create_all()
    # Seed database if empty
    from models import Paper
    if Paper.query.count() == 0:
        seed_data.seed(db)
    # Remove this handler after first execution
    app.before_request_funcs[None].remove(create_tables)


@app.cli.command('seed')
def seed_command():
    """Seed the database with sample data."""
    db.create_all()
    seed_data.seed(db)
    click.echo('Database seeded successfully.')


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
