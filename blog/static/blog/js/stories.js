let currentStories = [];
let currentIndex = 0;
let storyTimer = null;
const STORY_DURATION = 5000;

function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

function openStoryViewer(username) {
    const dataBlock = document.getElementById(`story-data-${username}`);
    if (!dataBlock) return;

    currentStories = Array.from(dataBlock.querySelectorAll('.story-item')).map(el => ({
        type: el.dataset.type,
        src: el.dataset.src,
        id: el.dataset.id,
        mine: el.dataset.mine === '1',
    }));

    currentIndex = 0;
    document.getElementById('story-viewer').classList.add('active');
    showStory();
}

function showStory() {
    const container = document.getElementById('story-media-container');
    const deleteBtn = document.getElementById('story-delete-btn');
    const story = currentStories[currentIndex];

    if (!story) {
        closeStoryViewer();
        return;
    }

    container.innerHTML = '';
    if (story.type === 'image') {
        const img = document.createElement('img');
        img.src = story.src;
        container.appendChild(img);
    } else {
        const video = document.createElement('video');
        video.src = story.src;
        video.autoplay = true;
        video.muted = true;
        container.appendChild(video);
    }

    deleteBtn.style.display = story.mine ? 'block' : 'none';
    deleteBtn.dataset.storyId = story.id;

    resetProgress();
    startTimer();
}

function resetProgress() {
    const progress = document.getElementById('story-progress');
    progress.style.transition = 'none';
    progress.style.width = '0%';
    void progress.offsetWidth;
    progress.style.transition = `width ${STORY_DURATION}ms linear`;
    progress.style.width = '100%';
}

function startTimer() {
    clearTimeout(storyTimer);
    storyTimer = setTimeout(nextStory, STORY_DURATION);
}

function nextStory() {
    currentIndex++;
    if (currentIndex >= currentStories.length) {
        closeStoryViewer();
    } else {
        showStory();
    }
}

function closeStoryViewer() {
    clearTimeout(storyTimer);
    document.getElementById('story-viewer').classList.remove('active');
    document.getElementById('story-media-container').innerHTML = '';
}

function deleteCurrentStory() {
    const storyId = document.getElementById('story-delete-btn').dataset.storyId;
    if (!confirm('Удалить эту историю?')) return;

    const csrftoken = getCookie('csrftoken');
    fetch(`/stories/${storyId}/delete/`, {
        method: 'POST',
        headers: { 'X-CSRFToken': csrftoken },
    }).then(() => {
        location.reload();
    });
}

document.addEventListener('DOMContentLoaded', () => {
    const content = document.querySelector('.story-viewer-content');
    if (!content) return;

    content.addEventListener('click', (e) => {
        if (e.target.closest('.story-close') || e.target.closest('.story-delete-btn')) return;
        const rect = content.getBoundingClientRect();
        const clickX = e.clientX - rect.left;
        if (clickX < rect.width / 2) {
            prevStory();
        } else {
            nextStory();
        }
    });
});