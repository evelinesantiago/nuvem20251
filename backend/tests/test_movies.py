import pytest
from app import app, db, Movie
import json

@pytest.fixture
def client():
    """Fixture que cria um cliente de teste da aplicação Flask."""
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_2'] = 'sqlite:///:memory:'
    
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
            yield client
            db.drop_all()

@pytest.fixture
def sample_movie():
    """Fixture que retorna dados de exemplo para um filme."""
    return {
        'title': 'Filme de Teste',
        'director': 'Diretor de Teste',
        'year': 2023,
        'genre': 'Drama',
        'rating': 8.5,
        'description': 'Um filme para testes unitários'
    }

class TestMovieAPI:
    """Testes para a API de filmes."""
    
    def test_health_check(self, client):
        """Testa o endpoint de health check."""
        response = client.get('/health')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['status'] == 'healthy'
        assert 'timestamp' in data
    
    def test_get_movies_empty(self, client):
        """Testa listagem quando não há filmes."""
        response = client.get('/api/movies')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['movies'] == []
        assert data['total'] == 0
        assert data['pages'] == 0
        assert data['current_page'] == 1
    
    def test_create_movie(self, client, sample_movie):
        """Testa criação de um filme."""
        response = client.post('/api/movies',
                             data=json.dumps(sample_movie),
                             content_type='application/json')
        
        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['title'] == sample_movie['title']
        assert data['director'] == sample_movie['director']
        assert data['year'] == sample_movie['year']
        assert data['genre'] == sample_movie['genre']
        assert data['rating'] == sample_movie['rating']
        assert 'id' in data
        assert 'created_at' in data
    
    def test_create_movie_missing_required_fields(self, client):
        """Testa criação de filme com campos obrigatórios faltando."""
        incomplete_movie = {
            'title': 'Filme Incompleto'
            # Faltam director, year, genre
        }
        
        response = client.post('/api/movies',
                             data=json.dumps(incomplete_movie),
                             content_type='application/json')
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
    
    def test_get_movie_by_id(self, client, sample_movie):
        """Testa busca de filme por ID."""
        # Primeiro, criar um filme
        create_response = client.post('/api/movies',
                                    data=json.dumps(sample_movie),
                                    content_type='application/json')
        created_movie = json.loads(create_response.data)
        movie_id = created_movie['id']
        
        # Buscar o filme por ID
        response = client.get(f'/api/movies/{movie_id}')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['id'] == movie_id
        assert data['title'] == sample_movie['title']
    
    def test_get_movie_not_found(self, client):
        """Testa busca de filme inexistente."""
        response = client.get('/api/movies/999')
        assert response.status_code == 404
    
    def test_update_movie(self, client, sample_movie):
        """Testa atualização de filme."""
        # Criar filme
        create_response = client.post('/api/movies',
                                    data=json.dumps(sample_movie),
                                    content_type='application/json')
        created_movie = json.loads(create_response.data)
        movie_id = created_movie['id']
        
        # Atualizar filme
        update_data = {'title': 'Título Atualizado', 'rating': 9.0}
        response = client.put(f'/api/movies/{movie_id}',
                            data=json.dumps(update_data),
                            content_type='application/json')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['title'] == 'Título Atualizado'
        assert data['rating'] == 9.0
        assert data['director'] == sample_movie['director']  # Campo não alterado
    
    def test_delete_movie(self, client, sample_movie):
        """Testa exclusão de filme."""
        # Criar filme
        create_response = client.post('/api/movies',
                                    data=json.dumps(sample_movie),
                                    content_type='application/json')
        created_movie = json.loads(create_response.data)
        movie_id = created_movie['id']
        
        # Excluir filme
        response = client.delete(f'/api/movies/{movie_id}')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'message' in data
        
        # Verificar que o filme foi excluído
        get_response = client.get(f'/api/movies/{movie_id}')
        assert get_response.status_code == 404
    
    def test_search_movies(self, client):
        """Testa busca de filmes por termo."""
        # Criar alguns filmes de teste
        movies = [
            {
                'title': 'Batman Begins',
                'director': 'Christopher Nolan',
                'year': 2005,
                'genre': 'Ação'
            },
            {
                'title': 'Interstellar',
                'director': 'Christopher Nolan',
                'year': 2014,
                'genre': 'Ficção Científica'
            },
            {
                'title': 'Titanic',
                'director': 'James Cameron',
                'year': 1997,
                'genre': 'Drama'
            }
        ]
        
        # Criar filmes
        for movie in movies:
            client.post('/api/movies',
                       data=json.dumps(movie),
                       content_type='application/json')
        
        # Buscar por "Nolan" (diretor)
        response = client.get('/api/movies?search=Nolan')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert len(data['movies']) == 2
        assert data['total'] == 2
        
        # Buscar por "Batman" (título)
        response = client.get('/api/movies?search=Batman')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert len(data['movies']) == 1
        assert data['movies'][0]['title'] == 'Batman Begins'
    
    def test_pagination(self, client):
        """Testa paginação da listagem de filmes."""
        # Criar 15 filmes para testar paginação
        for i in range(15):
            movie = {
                'title': f'Filme {i+1}',
                'director': f'Diretor {i+1}',
                'year': 2020 + i,
                'genre': 'Teste'
            }
            client.post('/api/movies',
                       data=json.dumps(movie),
                       content_type='application/json')
        
        # Primeira página (10 filmes por padrão)
        response = client.get('/api/movies?page=1')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert len(data['movies']) == 10
        assert data['total'] == 15
        assert data['pages'] == 2
        assert data['current_page'] == 1
        
        # Segunda página (5 filmes restantes)
        response = client.get('/api/movies?page=2')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert len(data['movies']) == 5
        assert data['current_page'] == 2
        
        # Testar per_page personalizado
        response = client.get('/api/movies?per_page=5&page=1')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert len(data['movies']) == 5
        assert data['pages'] == 3

class TestMovieModel:
    """Testes para o modelo Movie."""
    
    def test_movie_creation(self):
        """Testa criação de objeto Movie."""
        movie = Movie(
            title='Filme de Teste',
            director='Diretor de Teste',
            year=2023,
            genre='Drama',
            rating=8.5,
            description='Descrição de teste'
        )
        
        assert movie.title == 'Filme de Teste'
        assert movie.director == 'Diretor de Teste'
        assert movie.year == 2023
        assert movie.genre == 'Drama'
        assert movie.rating == 8.5
        assert movie.description == 'Descrição de teste'
    
    def test_movie_to_dict(self):
        """Testa conversão do modelo para dicionário."""
        movie = Movie(
            title='Filme de Teste',
            director='Diretor de Teste',
            year=2023,
            genre='Drama'
        )
        
        movie_dict = movie.to_dict()
        
        assert movie_dict['title'] == 'Filme de Teste'
        assert movie_dict['director'] == 'Diretor de Teste'
        assert movie_dict['year'] == 2023
        assert movie_dict['genre'] == 'Drama'
        assert 'id' in movie_dict
        assert 'created_at' in movie_dict
        assert 'updated_at' in movie_dict
