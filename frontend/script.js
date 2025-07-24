// Configuração da API
const API_BASE_URL = `${window.location.protocol}//${window.location.hostname}${window.location.port ? ':' + window.location.port : ''}/api`;

// Estado da aplicação
let currentPage = 1;
let totalPages = 1;
let isEditing = false;
let editingMovieId = null;
let searchTerm = '';

// Elementos DOM
const elements = {
    searchInput: document.getElementById('searchInput'),
    addMovieBtn: document.getElementById('addMovieBtn'),
    moviesContainer: document.getElementById('moviesContainer'),
    pagination: document.getElementById('pagination'),
    loading: document.getElementById('loading'),
    errorMessage: document.getElementById('errorMessage'),
    errorText: document.getElementById('errorText'),
    movieModal: document.getElementById('movieModal'),
    modalTitle: document.getElementById('modalTitle'),
    closeModal: document.getElementById('closeModal'),
    movieForm: document.getElementById('movieForm'),
    cancelBtn: document.getElementById('cancelBtn'),
    confirmModal: document.getElementById('confirmModal'),
    movieToDelete: document.getElementById('movieToDelete'),
    cancelDelete: document.getElementById('cancelDelete'),
    confirmDelete: document.getElementById('confirmDelete')
};

// Inicialização
document.addEventListener('DOMContentLoaded', function() {
    initializeEventListeners();
    loadMovies();
});

// Event Listeners
function initializeEventListeners() {
    // Busca
    elements.searchInput.addEventListener('input', debounce(handleSearch, 300));
    
    // Modal
    elements.addMovieBtn.addEventListener('click', openAddModal);
    elements.closeModal.addEventListener('click', closeModal);
    elements.cancelBtn.addEventListener('click', closeModal);
    
    // Form
    elements.movieForm.addEventListener('submit', handleSubmit);
    
    // Modal de confirmação
    elements.cancelDelete.addEventListener('click', closeConfirmModal);
    elements.confirmDelete.addEventListener('click', handleDelete);
    
    // Fechar modal ao clicar fora
    elements.movieModal.addEventListener('click', function(e) {
        if (e.target === elements.movieModal) {
            closeModal();
        }
    });
    
    elements.confirmModal.addEventListener('click', function(e) {
        if (e.target === elements.confirmModal) {
            closeConfirmModal();
        }
    });
}

// Funções de carregamento
async function loadMovies(page = 1) {
    showLoading(true);
    hideError();
    
    try {
        const url = new URL(`${API_BASE_URL}/movies`);
        url.searchParams.append('page', page);
        url.searchParams.append('per_page', 9);
        
        if (searchTerm) {
            url.searchParams.append('search', searchTerm);
        }
        
        const response = await fetch(url);
        
        if (!response.ok) {
            throw new Error(`Erro ${response.status}: ${response.statusText}`);
        }
        
        const data = await response.json();
        
        currentPage = data.current_page;
        totalPages = data.pages;
        
        renderMovies(data.movies);
        renderPagination();
        
    } catch (error) {
        console.error('Erro ao carregar filmes:', error);
        showError('Erro ao carregar filmes. Verifique sua conexão.');
    } finally {
        showLoading(false);
    }
}

// Renderização
function renderMovies(movies) {
    if (!movies || movies.length === 0) {
        elements.moviesContainer.innerHTML = `
            <div class="empty-state">
                <i class="fas fa-film"></i>
                <h3>Nenhum filme encontrado</h3>
                <p>Adicione alguns filmes para começar!</p>
            </div>
        `;
        return;
    }
    
    elements.moviesContainer.innerHTML = movies.map(movie => `
        <div class="movie-card" data-id="${movie.id}">
            <div class="movie-header">
                <h3 class="movie-title">${escapeHtml(movie.title)}</h3>
                <div class="movie-actions">
                    <button class="btn-icon edit" onclick="openEditModal(${movie.id})" title="Editar">
                        <i class="fas fa-edit"></i>
                    </button>
                    <button class="btn-icon delete" onclick="openDeleteModal(${movie.id}, '${escapeHtml(movie.title)}')" title="Excluir">
                        <i class="fas fa-trash"></i>
                    </button>
                </div>
            </div>
            
            <div class="movie-info">
                <div class="movie-meta">
                    <span><i class="fas fa-user"></i> ${escapeHtml(movie.director)}</span>
                    <span><i class="fas fa-calendar"></i> ${movie.year}</span>
                </div>
                
                <div class="movie-category">${escapeHtml(movie.category)}</div>
            </div>
        </div>
    `).join('');
}

function renderPagination() {
    if (totalPages <= 1) {
        elements.pagination.innerHTML = '';
        return;
    }
    
    let paginationHtml = '';
    
    // Botão anterior
    paginationHtml += `
        <button onclick="loadMovies(${currentPage - 1})" ${currentPage === 1 ? 'disabled' : ''}>
            <i class="fas fa-chevron-left"></i> Anterior
        </button>
    `;
    
    // Números das páginas
    const startPage = Math.max(1, currentPage - 2);
    const endPage = Math.min(totalPages, currentPage + 2);
    
    if (startPage > 1) {
        paginationHtml += `<button onclick="loadMovies(1)">1</button>`;
        if (startPage > 2) {
            paginationHtml += `<span>...</span>`;
        }
    }
    
    for (let i = startPage; i <= endPage; i++) {
        paginationHtml += `
            <button onclick="loadMovies(${i})" ${i === currentPage ? 'class="active"' : ''}>
                ${i}
            </button>
        `;
    }
    
    if (endPage < totalPages) {
        if (endPage < totalPages - 1) {
            paginationHtml += `<span>...</span>`;
        }
        paginationHtml += `<button onclick="loadMovies(${totalPages})">${totalPages}</button>`;
    }
    
    // Botão próximo
    paginationHtml += `
        <button onclick="loadMovies(${currentPage + 1})" ${currentPage === totalPages ? 'disabled' : ''}>
            Próximo <i class="fas fa-chevron-right"></i>
        </button>
    `;
    
    elements.pagination.innerHTML = paginationHtml;
}

// Funções de modal
function openAddModal() {
    isEditing = false;
    editingMovieId = null;
    elements.modalTitle.textContent = 'Adicionar Filme';
    elements.movieForm.reset();
    elements.movieModal.classList.remove('hidden');
}

async function openEditModal(movieId) {
    try {
        showLoading(true);
        const response = await fetch(`${API_BASE_URL}/movies/${movieId}`);
        
        if (!response.ok) {
            throw new Error('Erro ao carregar dados do filme');
        }
        
        const movie = await response.json();
        
        isEditing = true;
        editingMovieId = movieId;
        elements.modalTitle.textContent = 'Editar Filme';
        
        // Preencher o formulário
        document.getElementById('title').value = movie.title || '';
        document.getElementById('year').value = movie.year || '';
        document.getElementById('category').value = movie.category || '';
        document.getElementById('director').value = movie.director || '';
        
        elements.movieModal.classList.remove('hidden');
        
    } catch (error) {
        console.error('Erro ao carregar filme:', error);
        showError('Erro ao carregar dados do filme');
    } finally {
        showLoading(false);
    }
}

function closeModal() {
    elements.movieModal.classList.add('hidden');
    elements.movieForm.reset();
    isEditing = false;
    editingMovieId = null;
}

function openDeleteModal(movieId, movieTitle) {
    elements.movieToDelete.textContent = movieTitle;
    elements.confirmModal.dataset.movieId = movieId;
    elements.confirmModal.classList.remove('hidden');
}

function closeConfirmModal() {
    elements.confirmModal.classList.add('hidden');
    delete elements.confirmModal.dataset.movieId;
}

// Handlers
function handleSearch(e) {
    searchTerm = e.target.value.trim();
    currentPage = 1;
    loadMovies(1);
}

async function handleSubmit(e) {
    e.preventDefault();
    
    const formData = new FormData(elements.movieForm);
    const movieData = {
        title: formData.get('title'),
        year: parseInt(formData.get('year')),
        category: formData.get('category'),
        director: formData.get('director')
    };
    
    // 1. Determina o método e a URL antes de qualquer coisa
    const url = isEditing ? `${API_BASE_URL}/movies/${editingMovieId}` : `${API_BASE_URL}/movies`;
    const method = isEditing ? 'PUT' : 'POST';
    
    // 2. Determina a mensagem de sucesso AGORA, enquanto o estado está correto
    const successMessage = method === 'PUT' ? 'Filme atualizado com sucesso!' : 'Filme adicionado com sucesso!';

    try {
        showLoading(true);
        
        const response = await fetch(url, {
            method: method,
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(movieData)
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || 'Erro ao salvar filme');
        }
        
        // 3. Agora que a operação foi um sucesso, podemos executar as ações
        closeModal();
        await loadMovies(currentPage); // Recarrega os filmes para mostrar a nova adição/alteração
        showSuccessMessage(successMessage); // Mostra a mensagem correta
        
    } catch (error) {
        console.error('Erro ao salvar filme:', error);
        showError(error.message || 'Erro ao salvar filme');
    } finally {
        showLoading(false);
    }
}

async function handleDelete() {
    const movieId = elements.confirmModal.dataset.movieId;
    
    try {
        showLoading(true);
        
        const response = await fetch(`${API_BASE_URL}/movies/${movieId}`, {
            method: 'DELETE'
        });
        
        if (!response.ok) {
            throw new Error('Erro ao excluir filme');
        }
        
        closeConfirmModal();
        loadMovies(currentPage);
        
        showSuccessMessage('Filme excluído com sucesso!');
        
    } catch (error) {
        console.error('Erro ao excluir filme:', error);
        showError('Erro ao excluir filme');
    } finally {
        showLoading(false);
    }
}

// Funções utilitárias
function showLoading(show) {
    if (show) {
        elements.loading.classList.remove('hidden');
    } else {
        elements.loading.classList.add('hidden');
    }
}

function showError(message) {
    elements.errorText.textContent = message;
    elements.errorMessage.classList.remove('hidden');
    
    // Auto-hide após 5 segundos
    setTimeout(() => {
        hideError();
    }, 5000);
}

function hideError() {
    elements.errorMessage.classList.add('hidden');
}

function showSuccessMessage(message) {
    // Criar e mostrar mensagem de sucesso temporária
    const successDiv = document.createElement('div');
    successDiv.className = 'success-message';
    successDiv.innerHTML = `
        <i class="fas fa-check-circle"></i>
        <p>${message}</p>
    `;
    
    // Adicionar estilos inline para a mensagem de sucesso
    successDiv.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: #d4edda;
        color: #155724;
        padding: 15px;
        border-radius: 6px;
        border: 1px solid #c3e6cb;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        z-index: 9999;
        display: flex;
        align-items: center;
        gap: 10px;
    `;
    
    document.body.appendChild(successDiv);
    
    // Remover após 3 segundos
    setTimeout(() => {
        successDiv.remove();
    }, 3000);
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}
