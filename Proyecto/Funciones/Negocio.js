let maxLength = 0; 

async function fetchBusinessDetails() {
    const urlParams = new URLSearchParams(window.location.search);
    const businessId = urlParams.get('id'); 

    const businessUrl = `http://localhost:8000/negocios/${businessId}/`;
    const reviewsUrl = `http://localhost:8000/reviews/${businessId}/?max_length=${maxLength}`;

    try {
        const [businessResponse, reviewsResponse] = await Promise.all([
            fetch(businessUrl),
            fetch(reviewsUrl),
        ]);

        const businessData = await businessResponse.json();
        const reviewsData = await reviewsResponse.json();
        
        const spinner = document.getElementById('loading-spinner');
        if (spinner) {
            spinner.remove();  
        }

        document.getElementById('business-section').style.display = 'flex';
        document.getElementById('business-rating-section').style.display = 'block';
        document.getElementById('comments-section').style.display = 'block';
        
        document.getElementById('business-name').innerText = businessData.negocio.name;
        document.getElementById('business-image').src = businessData.negocio.image || 'images/Negocio.png';
        document.getElementById('business-address').innerText = `${businessData.negocio.address}, ${businessData.negocio.city}, ${businessData.negocio.state}, ${businessData.negocio.postal_code}`;
        document.getElementById('business-rating-number').innerText = businessData.negocio.stars;

        const rating = businessData.negocio.stars;
        const starsContainer = document.getElementById('business-rating');
        const fullStars = Math.floor(rating);
        const halfStar = rating % 1 !== 0;

        starsContainer.innerHTML = '';
        for (let i = 0; i < fullStars; i++) {
            starsContainer.innerHTML += '<span class="star">★</span>';
        }

        if (halfStar) {
            starsContainer.innerHTML += '<span class="star">☆</span>';
        }

        for (let i = fullStars + (halfStar ? 1 : 0); i < 5; i++) {
            starsContainer.innerHTML += '<span class="inactive">☆</span>';
        }

        const hours = businessData.negocio.hours;
        if (!hours || Object.keys(hours).length === 0) {
            document.getElementById('business-schedule').innerText = "Horario desconocido";
            const table = document.getElementById('business-hours');
            if (table) table.remove(); 
        } else {
            document.getElementById('business-schedule').innerText = "Horario disponible";
            const table = document.getElementById('business-hours');
            if (table) table.style.display = 'table';

   
            const hoursRow = document.getElementById('hours-row');
            let hoursHTML = '';
            const days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];
            days.forEach(day => {
                hoursHTML += `<td>${hours[day] || 'No disponible'}</td>`;
            });

            hoursRow.innerHTML = hoursHTML;
        }

        const commentsBox = document.getElementById('business-comments');
        commentsBox.innerHTML = ''; 


        if (reviewsResponse.ok) {
            const commentsCount = reviewsData.reseñas.length;
            document.getElementById('comments-count').innerText = commentsCount;
            reviewsData.reseñas.forEach(review => {
                const reviewDiv = document.createElement('div');
                reviewDiv.classList.add('review', 'p-3', 'rounded', 'mb-3', 'border');

                const reviewRating = review.stars;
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

                reviewDiv.innerHTML = `
                <div class="review-header d-flex justify-content-between">
                    <span class="user-name fw-bold">${review.user_name}</span>
                    <span class="review-date">${review.date}</span>
                </div>
                <div class="review-body mt-2">
                    <p>${review.text}</p>
                </div>
                <div class="review-footer d-flex justify-content-between align-items-center">
                    <div>
                        <button id="useful-button-${review.review_id}" class="btn btn-sm btn-outline-primary" onclick="incrementReviewStat('${review.review_id}', 'useful')">
                            👍 <span id="useful-count-${review.review_id}">${review.useful}</span>
                        </button>
                        <button id="funny-button-${review.review_id}" class="btn btn-sm btn-outline-primary" onclick="incrementReviewStat('${review.review_id}', 'funny')">
                            😂 <span id="funny-count-${review.review_id}">${review.funny}</span>
                        </button>
                        <button id="cool-button-${review.review_id}" class="btn btn-sm btn-outline-primary" onclick="incrementReviewStat('${review.review_id}', 'cool')">
                            😎 <span id="cool-count-${review.review_id}">${review.cool}</span>
                        </button>
                    </div>
                    <div>
                        <span class="stars">${reviewStars}</span>
                    </div>
                </div>
            `;
                commentsBox.appendChild(reviewDiv);
            });
        } else {
            document.getElementById('comments-count').innerText = 0;
        }

    } catch (error) {
        console.error('Error al cargar los detalles del negocio:', error);
    }
}

function onSliderInput() {
    const lengthSlider = document.getElementById('length-slider');
    const lengthValueDisplay = document.getElementById('length-value');
    const newMaxLength = lengthSlider.value;

    lengthValueDisplay.innerText = newMaxLength;
}

function onSliderChange() {
    const lengthSlider = document.getElementById('length-slider');
    const newMaxLength = lengthSlider.value;

    maxLength = newMaxLength;

    fetchBusinessDetails();
}

window.onload = function () {

    fetchBusinessDetails();
    const lengthSlider = document.getElementById('length-slider');
    lengthSlider.addEventListener('input', onSliderInput); 

    lengthSlider.addEventListener('change', onSliderChange); 
}


let clickedReviews = new Set();

async function incrementReviewStat(reviewId, value) {
    const key = `${reviewId}-${value}`;
    const button = document.getElementById(`${value}-button-${reviewId}`);
    const countElement = document.getElementById(`${value}-count-${reviewId}`);

    let actualizacion = 0; 
    if (clickedReviews.has(key)) {
        actualizacion = 1;
        button.style.backgroundColor = '';  
        button.style.color = '#080404';
        clickedReviews.delete(key); 
        countElement.textContent = parseInt(countElement.textContent) - 1;
    } else {
        actualizacion = 0;
        button.style.backgroundColor = '#092c42';
        button.style.color = '#fff'; 
        clickedReviews.add(key); 
        countElement.textContent = parseInt(countElement.textContent) + 1;
    }

    try {
        const response = await fetch(`http://localhost:8000/review/${reviewId}?value=${value}&actualizacion=${actualizacion}`, {
            method: "PUT",
            headers: {
                "Content-Type": "application/json",
            },
        });

        if (!response.ok) {
            throw new Error("No se pudo actualizar el valor.");
        }

    } catch (error) {
        console.error(error);
        alert("Ocurrió un error al intentar actualizar el valor.");
    }
}
