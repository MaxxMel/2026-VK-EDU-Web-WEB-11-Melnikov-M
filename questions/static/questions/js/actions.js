function getCookie(name) {
    const cookie = document.cookie
        .split('; ')
        .find((item) => item.startsWith(`${name}=`));
    return cookie ? decodeURIComponent(cookie.split('=')[1]) : '';
}

function errorMessage(data) {
    if (data.error) {
        return data.error;
    }
    if (data.errors) {
        return Object.values(data.errors)
            .flat()
            .map((error) => error.message)
            .join('\n');
    }
    return 'Не удалось выполнить запрос.';
}

async function sendAction(url, data) {
    const response = await fetch(url, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/x-www-form-urlencoded',
            'X-CSRFToken': getCookie('csrftoken'),
            'X-Requested-With': 'XMLHttpRequest',
        },
        body: new URLSearchParams(data),
    });

    let payload;
    try {
        payload = await response.json();
    } catch {
        throw new Error(`Ошибка сервера (${response.status}).`);
    }

    if (response.status === 401 && payload.login_url) {
        const next = encodeURIComponent(
            `${window.location.pathname}${window.location.search}${window.location.hash}`,
        );
        window.location.href = `${payload.login_url}?next=${next}`;
        return null;
    }
    if (!response.ok) {
        throw new Error(errorMessage(payload));
    }
    return payload;
}

document.addEventListener('click', async (event) => {
    const voteButton = event.target.closest('.js-vote');
    if (voteButton) {
        try {
            const objectType = voteButton.dataset.objectType;
            const payload = await sendAction(voteButton.dataset.url, {
                [objectType]: voteButton.dataset.objectId,
                value: voteButton.dataset.value,
            });
            if (!payload) {
                return;
            }
            document.getElementById(
                `${objectType}-rating-${voteButton.dataset.objectId}`,
            ).textContent = payload.rating;
            voteButton.closest('[role="group"]')
                .querySelectorAll('.js-vote')
                .forEach((button) => {
                    button.disabled = true;
                    button.title = 'Вы уже оценили эту запись';
                });
        } catch (error) {
            window.alert(error.message);
        }
        return;
    }

    const correctButton = event.target.closest('.js-correct');
    if (correctButton) {
        try {
            const payload = await sendAction(correctButton.dataset.url, {
                question: correctButton.dataset.questionId,
                answer: correctButton.dataset.answerId,
            });
            if (payload) {
                window.location.hash = `answer-${payload.answer_id}`;
                window.location.reload();
            }
        } catch (error) {
            window.alert(error.message);
        }
    }
});
