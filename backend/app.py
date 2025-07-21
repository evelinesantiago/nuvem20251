from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
import os
from datetime import datetime
import logging

# Configuração de logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

# Configuração do banco de dados
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv(
    'DATABASE_URL',
    'postgresql://username:password@localhost/moviesdb'
)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Modelo do Filme
class Movie(db.Model):
    __tablename__ = 'movies'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    year = db.Column(db.Integer, nullable=False)
    category = db.Column(db.String(50), nullable=False)
    director = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'year': self.year,
            'category': self.category,
            'director': self.director,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

# Rota de health check
@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy', 'timestamp': datetime.utcnow().isoformat()})

# Rotas da API
@app.route('/api/movies', methods=['GET'])
def get_movies():
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        search = request.args.get('search', '')
        
        query = Movie.query
        
        if search:
            query = query.filter(
                db.or_(
                    Movie.title.ilike(f'%{search}%'),
                    Movie.director.ilike(f'%{search}%'),
                    Movie.category.ilike(f'%{search}%')
                )
            )
        
        movies = query.paginate(
            page=page, 
            per_page=per_page, 
            error_out=False
        )
        
        return jsonify({
            'movies': [movie.to_dict() for movie in movies.items],
            'total': movies.total,
            'pages': movies.pages,
            'current_page': page
        })
    except Exception as e:
        logger.error(f"Error fetching movies: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/movies', methods=['POST'])
def create_movie():
    try:
        data = request.get_json()
        
        # Validação básica
        required_fields = ['title', 'year', 'category', 'director']
        for field in required_fields:
            if field not in data or not data[field]:
                return jsonify({'error': f'{field} is required'}), 400
        
        movie = Movie(
            title=data['title'],
            year=data['year'],
            category=data['category'],
            director=data['director']
        )
        
        db.session.add(movie)
        db.session.commit()
        
        logger.info(f"Movie created: {movie.title}")
        return jsonify(movie.to_dict()), 201
    except Exception as e:
        logger.error(f"Error creating movie: {str(e)}")
        db.session.rollback()
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/movies/<int:movie_id>', methods=['GET'])
def get_movie(movie_id):
    try:
        movie = Movie.query.get_or_404(movie_id)
        return jsonify(movie.to_dict())
    except Exception as e:
        logger.error(f"Error fetching movie {movie_id}: {str(e)}")
        return jsonify({'error': 'Movie not found'}), 404

@app.route('/api/movies/<int:movie_id>', methods=['PUT'])
def update_movie(movie_id):
    try:
        movie = Movie.query.get_or_404(movie_id)
        data = request.get_json()
        
        # Atualizar campos
        if 'title' in data:
            movie.title = data['title']
        if 'year' in data:
            movie.year = data['year']
        if 'category' in data:
            movie.category = data['category']
        if 'director' in data:
            movie.director = data['director']
        
        movie.updated_at = datetime.utcnow()
        db.session.commit()
        
        logger.info(f"Movie updated: {movie.title}")
        return jsonify(movie.to_dict())
    except Exception as e:
        logger.error(f"Error updating movie {movie_id}: {str(e)}")
        db.session.rollback()
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/movies/<int:movie_id>', methods=['DELETE'])
def delete_movie(movie_id):
    try:
        movie = Movie.query.get_or_404(movie_id)
        db.session.delete(movie)
        db.session.commit()
        
        logger.info(f"Movie deleted: {movie.title}")
        return jsonify({'message': 'Movie deleted successfully'})
    except Exception as e:
        logger.error(f"Error deleting movie {movie_id}: {str(e)}")
        db.session.rollback()
        return jsonify({'error': 'Internal server error'}), 500

# Inicialização do banco de dados
def create_tables():
    try:
        with app.app_context():
            db.create_all()
            logger.info("Database tables created successfully")
    except Exception as e:
        logger.error(f"Error creating database tables: {str(e)}")

# Criar tabelas na inicialização
create_tables()

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('FLASK_ENV') == 'development'
    app.run(host='0.0.0.0', port=port, debug=debug)
