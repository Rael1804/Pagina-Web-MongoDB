async function fetchAmigos(userId) {
    const url = `http://localhost:8000/amigos/${userId}`;

    try {
        const response = await fetch(url);
        const data = await response.json();

        const titulo = document.getElementById('titulo');
        if (data.name) {
            titulo.innerHTML = `Amigos de <strong>${data.name}</strong>`;
        }

        const grid = document.getElementById('grid');
        grid.innerHTML = '';
        data.items.forEach(amigo => {
            console.log(amigo);
            const col = document.createElement('div');
            col.classList.add('col');

            const reviewRating = amigo.average_stars;
            let reviewStars = '';
            const reviewFullStars = Math.floor(reviewRating);
            const reviewHalfStar = reviewRating % 1 !== 0;

            for (let i = 0; i < reviewFullStars; i++) {
                reviewStars += '★';
            }
            if (reviewHalfStar) {
                reviewStars += '☆';
            }
            for (let i = reviewFullStars + (reviewHalfStar ? 1 : 0); i < 5; i++) {
                reviewStars += '☆';
            }

            col.innerHTML = `
                <div class="grid-item">
                    <img src="images/Usuario.png" alt="${amigo.name}">
                    <div class="text-container">
                        <a href="Usuario.html?id=${amigo.user_id}" class="name">${amigo.name}</a>
                        <span class="stars">${reviewStars}</span>
                    </div>
                </div>
            `;
            grid.appendChild(col);
        });

    } catch (error) {
        console.error("Error al obtener los amigos:", error);
    }
}

const urlParams = new URLSearchParams(window.location.search);
const userId = urlParams.get('id'); 
if (!userId) {
    console.error("No se encontró un 'id' en la URL.");
} else {
    fetchAmigos(userId);
}