function setTheme(theme) {
    document.getElementById("theme").value = theme;
}

async function generatePost() {
    const theme = document.getElementById("theme").value.trim();
    const language = document.getElementById("language").value;

    if (!theme) {
        alert("Please enter a theme for your post.");
        return;
    }

    const btn = document.getElementById("generateBtn");
    const loading = document.getElementById("loading");

    btn.disabled = true;
    btn.innerHTML = '<span class="btn-icon">⏳</span> Generating...';
    loading.style.display = "block";

    try {
        const response = await fetch("/.netlify/functions/generate", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ theme, language }),
        });

        if (!response.ok) {
            throw new Error(`Erreur serveur: ${response.status}`);
        }

        const data = await response.json();
        updatePreview(data);
    } catch (error) {
        console.error("Error:", error);
        alert("An error occurred. Check your API key and try again.");
    } finally {
        btn.disabled = false;
        btn.innerHTML = '<span class="btn-icon">✨</span> Generate Post';
        loading.style.display = "none";
    }
}

function updatePreview(data) {
    // Update TikTok preview
    const titleEl = document.getElementById("postTitle");
    titleEl.innerHTML = data.title.replace(/\s+(\S+\s*\S*)$/, "<br>$1");
    titleEl.classList.remove("updated");
    void titleEl.offsetWidth; // Reflow for animation
    titleEl.classList.add("updated");

    document.getElementById("postUsername").textContent = data.username;
    document.getElementById("postDescription").innerHTML =
        data.description.substring(0, 60) +
        "... <span class='more'>more</span>";
    document.getElementById("likesCount").textContent = data.likes;
    document.getElementById("commentsCount").textContent = data.comments;
    document.getElementById("viewsCount").textContent = "▷ " + data.views;

    // Update search tag with first hashtag
    if (data.hashtags && data.hashtags.length > 0) {
        const tag = data.hashtags[0].replace("#", "");
        document.getElementById("searchTag").textContent =
            `Search · ${tag} animation`;
    }

    // Update comment with random praise
    const praises = [
        "that's so beautiful! 🙏❤️😇",
        "this is so romantic! 💕✨",
        "omg this is me 😭💖",
        "beautiful story 🥺🙏💝",
        "love this so much ❤️🌹",
    ];
    const randomPraise = praises[Math.floor(Math.random() * praises.length)];
    document.getElementById("commentText").textContent = randomPraise;

    // Update post card
    document.getElementById("cardTitle").textContent = data.title;
    document.getElementById("cardDesc").textContent = data.description;

    const hashtagsEl = document.getElementById("cardHashtags");
    hashtagsEl.innerHTML = "";
    if (data.hashtags) {
        data.hashtags.forEach((tag) => {
            const span = document.createElement("span");
            span.className = "hashtag";
            span.textContent = tag.startsWith("#") ? tag : `#${tag}`;
            hashtagsEl.appendChild(span);
        });
    }

    // Show copy button
    document.getElementById("copyBtn").style.display = "block";

    // Add fade animation to card
    const card = document.getElementById("postCard");
    card.classList.remove("updated");
    void card.offsetWidth;
    card.classList.add("updated");
}

function copyPost() {
    const title = document.getElementById("cardTitle").textContent;
    const desc = document.getElementById("cardDesc").textContent;
    const hashtags = Array.from(
        document.getElementById("cardHashtags").children
    )
        .map((el) => el.textContent)
        .join(" ");

    const text = `${title}\n\n${desc}\n\n${hashtags}`;

    navigator.clipboard
        .writeText(text)
        .then(() => {
            const btn = document.getElementById("copyBtn");
            btn.textContent = "✅ Copied!";
            setTimeout(() => {
                btn.textContent = "📋 Copy post";
            }, 2000);
        })
        .catch(() => {
            // Fallback
            const ta = document.createElement("textarea");
            ta.value = text;
            document.body.appendChild(ta);
            ta.select();
            document.execCommand("copy");
            document.body.removeChild(ta);
        });
}

// Allow Enter key to generate
document.addEventListener("DOMContentLoaded", () => {
    document.getElementById("theme").addEventListener("keydown", (e) => {
        if (e.key === "Enter") generatePost();
    });
});
