# API Documentation

## Base URL
- **Local**: `http://localhost/api`
- **Production**: `https://api.movies-app.com/api`

## Authentication
Atualmente, a API não requer autenticação. Para uso em produção, considere implementar JWT ou OAuth.

## Endpoints

### Health Check
```http
GET /health
```

**Response:**
```json
{
    "status": "healthy",
    "timestamp": "2025-07-21T10:30:00.000Z"
}
```

### Get Movies
```http
GET /movies?page=1&per_page=10&search=query
```

**Query Parameters:**
- `page` (optional): Página atual (default: 1)
- `per_page` (optional): Itens por página (default: 10, max: 50)
- `search` (optional): Termo de busca (busca em título, diretor e gênero)

**Response:**
```json
{
    "movies": [
        {
            "id": 1,
            "title": "Título do Filme",
            "director": "Nome do Diretor",
            "year": 2023,
            "genre": "Drama",
            "rating": 8.5,
            "description": "Descrição do filme...",
            "created_at": "2025-07-21T10:00:00.000Z",
            "updated_at": "2025-07-21T10:00:00.000Z"
        }
    ],
    "total": 100,
    "pages": 10,
    "current_page": 1
}
```

### Create Movie
```http
POST /movies
Content-Type: application/json
```

**Request Body:**
```json
{
    "title": "Título do Filme",      // required
    "director": "Nome do Diretor",   // required
    "year": 2023,                    // required
    "genre": "Drama",                // required
    "rating": 8.5,                   // optional (0-10)
    "description": "Descrição..."    // optional
}
```

**Response (201 Created):**
```json
{
    "id": 1,
    "title": "Título do Filme",
    "director": "Nome do Diretor",
    "year": 2023,
    "genre": "Drama",
    "rating": 8.5,
    "description": "Descrição...",
    "created_at": "2025-07-21T10:00:00.000Z",
    "updated_at": "2025-07-21T10:00:00.000Z"
}
```

### Get Movie by ID
```http
GET /movies/{id}
```

**Response:**
```json
{
    "id": 1,
    "title": "Título do Filme",
    "director": "Nome do Diretor",
    "year": 2023,
    "genre": "Drama",
    "rating": 8.5,
    "description": "Descrição...",
    "created_at": "2025-07-21T10:00:00.000Z",
    "updated_at": "2025-07-21T10:00:00.000Z"
}
```

### Update Movie
```http
PUT /movies/{id}
Content-Type: application/json
```

**Request Body (todos os campos são opcionais):**
```json
{
    "title": "Novo Título",
    "director": "Novo Diretor",
    "year": 2024,
    "genre": "Comédia",
    "rating": 9.0,
    "description": "Nova descrição..."
}
```

**Response:**
```json
{
    "id": 1,
    "title": "Novo Título",
    "director": "Novo Diretor",
    "year": 2024,
    "genre": "Comédia",
    "rating": 9.0,
    "description": "Nova descrição...",
    "created_at": "2025-07-21T10:00:00.000Z",
    "updated_at": "2025-07-21T11:00:00.000Z"
}
```

### Delete Movie
```http
DELETE /movies/{id}
```

**Response:**
```json
{
    "message": "Movie deleted successfully"
}
```

## Error Responses

### 400 Bad Request
```json
{
    "error": "title is required"
}
```

### 404 Not Found
```json
{
    "error": "Movie not found"
}
```

### 500 Internal Server Error
```json
{
    "error": "Internal server error"
}
```

## Rate Limiting
Atualmente não há rate limiting implementado, mas é recomendado para produção.

## CORS
A API está configurada para aceitar requisições de qualquer origem durante o desenvolvimento. Em produção, configure adequadamente os domínios permitidos.

## Examples

### cURL Examples

**Create a new movie:**
```bash
curl -X POST http://localhost/api/movies \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Interstellar",
    "director": "Christopher Nolan",
    "year": 2014,
    "genre": "Ficção Científica",
    "rating": 8.7,
    "description": "Um grupo de exploradores usa um buraco de minhoca para viajar através do espaço."
  }'
```

**Get all movies:**
```bash
curl http://localhost/api/movies
```

**Search movies:**
```bash
curl "http://localhost/api/movies?search=nolan&page=1&per_page=5"
```

**Update a movie:**
```bash
curl -X PUT http://localhost/api/movies/1 \
  -H "Content-Type: application/json" \
  -d '{
    "rating": 9.0,
    "description": "Descrição atualizada do filme."
  }'
```

**Delete a movie:**
```bash
curl -X DELETE http://localhost/api/movies/1
```
