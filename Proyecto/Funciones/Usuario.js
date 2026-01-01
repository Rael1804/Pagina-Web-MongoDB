    async function cargarUsuario() {
    const urlParams = new URLSearchParams(window.location.search);
    const userId = urlParams.get('id');  


    if (!userId) {
        console.error("No se encontró un 'id' en la URL.");
        return;
    }

    try {
        const response = await fetch(`http://localhost:8000/usuario/${userId}`);
        if (!response.ok) {
            throw new Error(`Error al obtener datos: ${response.statusText}`);
        }

        const data = await response.json();

        console.log("Usuario obtenido:", data);

        if (data.usuario.name) {
            document.querySelector('.user-name').textContent = data.usuario.name;
        } else {
            document.querySelector('.user-name').textContent = "Nombre no disponible";
        }

        const friendsCount = data.usuario.friends_count || "No disponible";
        const reviewCount = data.usuario.review_count || "No disponible";
        const fans = data.usuario.fans || "No disponible";
        const cool = data.usuario.cool || "No disponible";
        const funny = data.usuario.funny || "No disponible";
        const useful = data.usuario.useful || "No disponible";
        let averageStars = data.usuario.average_stars;
        const elite = data.usuario.elite ? data.usuario.elite.join(', ') : "No disponible";

        document.querySelectorAll('.info-text span')[0].textContent = friendsCount;
        document.querySelectorAll('.info-text span')[1].textContent = reviewCount;
        document.querySelectorAll('.info-box')[0].textContent = fans;
        document.querySelectorAll('.info-box')[1].textContent = cool;
        document.querySelectorAll('.info-box')[2].textContent = funny;
        document.querySelectorAll('.info-box')[3].textContent = useful;

        if (typeof averageStars === 'number' && !isNaN(averageStars)) {
            averageStars = averageStars.toFixed(1); 
        } else {
            averageStars = "Sin calificaciones"; 
        }

        const stars = Math.floor(averageStars); 
        const halfStar = averageStars % 1 !== 0;
        const emptyStars = 5 - Math.ceil(averageStars);

        let starsHTML = '';

        starsHTML += '★'.repeat(stars);

        if (halfStar) {
            starsHTML += '☆';
        }

        starsHTML += '☆'.repeat(emptyStars);

        document.querySelector('.stars').innerHTML = starsHTML;

        document.querySelector('.rating-number').textContent = averageStars;

        document.querySelector("#profile-image").src = data.image || "images/Usuario.png";

        console.log("Elite: ", elite);

        const complimentsContainer = document.getElementById('compliments-info');
        const compliments = [
            { name: "Compliment Hot", value: data.usuario.compliment_hot },
            { name: "Compliment More", value: data.usuario.compliment_more },
            { name: "Compliment Profile", value: data.usuario.compliment_profile },
            { name: "Compliment Cute", value: data.usuario.compliment_cute },
            { name: "Compliment List", value: data.usuario.compliment_list },
            { name: "Compliment Note", value: data.usuario.compliment_note },
            { name: "Compliment Plain", value: data.usuario.compliment_plain },
            { name: "Compliment Cool", value: data.usuario.compliment_cool },
            { name: "Compliment Funny", value: data.usuario.compliment_funny },
            { name: "Compliment Writer", value: data.usuario.compliment_writer },
            { name: "Compliment Photos", value: data.usuario.compliment_photos }
        ];

        compliments.forEach(compliment => {
            if (compliment.value > 0) {
                const div = document.createElement('div');
                div.classList.add('compliment-item');
                div.innerHTML = `<strong>${compliment.name}:</strong> ${compliment.value}`;
                complimentsContainer.appendChild(div);
            }
        });

        document.querySelector('#view-friends-btn').addEventListener('click', function () {
            const userId = new URLSearchParams(window.location.search).get('id');
            if (userId) {
                window.location.href = `Amigos.html?id=${userId}`; 
            }
        });

    } catch (error) {
        console.error('Error cargando usuario:', error);
    }
}

async function eliminarUsuario() {
    const urlParams = new URLSearchParams(window.location.search);
    const userId = urlParams.get('id');

    if (!userId) {
        console.error("No se encontró un 'id' en la URL.");
        return;
    }

    document.getElementById("content").style.display = "none";
    document.getElementById("loading").style.display = "flex";

    try {
        const response = await fetch(`http://localhost:8000/usuario/${userId}`, {
            method: 'DELETE'
        });

        if (!response.ok) {
            throw new Error('Error al eliminar usuario');
        }

        window.location.href = "ListaUsuarios.html";
    } catch (error) {
        console.error('Error al eliminar el usuario:', error);
    }
}

document.getElementById("delete-btn").addEventListener("click", function () {
    const confirmDelete = confirm("¿Estás seguro de que quieres eliminar este usuario?");
    if (confirmDelete) {
        eliminarUsuario();
    }
});

window.onload = cargarUsuario;
