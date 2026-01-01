let page = 1;
const pageSize = 12; 
let totalPages = 1; 

async function fetchNegocios() {
    const search = document.getElementById('search-input').value; 
    const url = `http://localhost:8000/negocios?page=${page}&page_size=${pageSize}&search=${search}`;

    try {
        const response = await fetch(url);
        const data = await response.json();
        const grid = document.getElementById('grid');
        grid.innerHTML = '';

        data.items.forEach(negocio => {
            const col = document.createElement('div');
            col.classList.add('col');
            col.innerHTML = `
        <div class="grid-item">
            <img src="images/Negocio.png" alt="${negocio.name}">
        </div>
        <a href="Negocio.html?id=${negocio.business_id}" class="name">${negocio.name}</a>
    `;
            grid.appendChild(col);
        });

        totalPages = Math.ceil(data.total / pageSize);
        const vacio = document.getElementById('vacio');
        if (totalPages > 0) {
            displayPagination();

            vacio.innerHTML = '';
        } else {
            const pagination = document.getElementById('pagination');
            pagination.innerHTML = '';
            const col = document.createElement('div');
            col.classList.add('col');
            col.style.textAlign = 'center'; 

            col.innerHTML = ` <h5>No hay elementos que coincidan con la búsqueda</h5>   `;

            vacio.appendChild(col);
        }
    } catch (error) {
        console.error("Error al obtener los negocios:", error);
    }
}

document.getElementById('search-button').addEventListener('click', function () {
    fetchNegocios(); 
});


function displayPagination() {
    const pagination = document.getElementById('pagination');
    pagination.innerHTML = '';

    const start = Math.max(2, page - 5); 
    const end = Math.min(totalPages, page + 5);

    const firstButton = document.createElement('button');
    firstButton.innerText = '1';
    firstButton.classList.add('page-button');
    firstButton.onclick = () => {
        page = 1; 
        fetchNegocios(); 
    };
    pagination.appendChild(firstButton);

    if (start > 2) {
        const ellipsis = document.createElement('span');
        ellipsis.innerText = '...';
        pagination.appendChild(ellipsis);
    }

    for (let i = start; i <= end; i++) {
        const button = document.createElement('button');
        button.innerText = i;
        button.classList.add('page-button');
        button.onclick = () => {
            page = i; 
            fetchNegocios(); 
        };
        pagination.appendChild(button);
    }

    if (end < totalPages - 1) {
        const ellipsis = document.createElement('span');
        ellipsis.innerText = '...';
        pagination.appendChild(ellipsis);
    }

    if (end < totalPages) {
        for (let i = totalPages - 2; i <= totalPages; i++) {
            const button = document.createElement('button');
            button.innerText = i;
            button.classList.add('page-button');
            button.onclick = () => {
                page = i;
                fetchNegocios();
            };
            pagination.appendChild(button);
        }
    }
}

fetchNegocios();