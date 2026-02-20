// Thirukkural-only frontend
const tamilInput = document.getElementById('tamilInput');
const analyzeBtn = document.getElementById('analyzeBtn');
const clearBtn = document.getElementById('clearBtn');
const charCount = document.getElementById('charCount');

const resultsSection = document.getElementById('resultsSection');
const loadingSpinner = document.getElementById('loadingSpinner');
const resultsContent = document.getElementById('resultsContent');
const errorMessage = document.getElementById('errorMessage');
const resultHeader = document.getElementById('resultHeader');
const resultVerse = document.getElementById('resultVerse');
const verseText = document.getElementById('verseText');
const resultMeaning = document.getElementById('resultMeaning');
const meaningText = document.getElementById('meaningText');
const summaryText = document.getElementById('summaryText');
const sentimentBadge = document.getElementById('sentimentBadge');
const sourceBadge = document.getElementById('sourceBadge');

const FIXED_BOOK = 'thirukkural';

function updateCharCount() {
    charCount.textContent = tamilInput.value.length;
}

function clearAll() {
    tamilInput.value = '';
    updateCharCount();
    hideResults();
}

function hideResults() {
    resultsSection.style.display = 'none';
    resultsContent.style.display = 'none';
    errorMessage.style.display = 'none';
}

function showLoading() {
    resultsSection.style.display = 'block';
    loadingSpinner.style.display = 'block';
    resultsContent.style.display = 'none';
    errorMessage.style.display = 'none';
}

function hideLoading() {
    loadingSpinner.style.display = 'none';
}

function showError(message) {
    hideLoading();
    resultsContent.style.display = 'none';
    errorMessage.style.display = 'block';
    errorMessage.textContent = '❌ ' + message;
}

function displayResults(data) {
    hideLoading();
    resultsContent.style.display = 'block';
    errorMessage.style.display = 'none';

    const bookTitle = data.book_type || 'Thirukkural';
    const verseNum = data.verse_number || '';
    resultHeader.textContent = `${bookTitle} - பாடல் ${verseNum}`;

    if (data.verse_text) {
        resultVerse.style.display = 'block';
        verseText.textContent = data.verse_text;
    } else {
        resultVerse.style.display = 'none';
    }

    if (data.meaning) {
        resultMeaning.style.display = 'block';
        meaningText.innerHTML = data.meaning;
    } else {
        resultMeaning.style.display = 'none';
    }

    let summaryHtml = '';
    if (data.confidence !== undefined) {
        const conf = Math.round(data.confidence);
        const matchQuality = data.match_quality || 'unknown';
        let qualityColor = '#666';
        let qualityIcon = '🔍';
        if (matchQuality === 'excellent') {
            qualityColor = '#28a745';
            qualityIcon = '✅';
        } else if (matchQuality === 'good') {
            qualityColor = '#17a2b8';
            qualityIcon = '👍';
        } else if (matchQuality === 'fair') {
            qualityColor = '#ffc107';
            qualityIcon = '⚠️';
        } else if (matchQuality === 'weak') {
            qualityColor = '#dc3545';
            qualityIcon = '⚡';
        }
        summaryHtml += `<div style="background: #f8f9fa; padding: 10px; border-radius: 5px; margin-bottom: 15px;">`;
        summaryHtml += `<strong style="color: ${qualityColor};">${qualityIcon} Search Quality: ${matchQuality.toUpperCase()}</strong><br>`;
        summaryHtml += `<strong>📊 Confidence Score:</strong> ${conf}%<br>`;
        if (data.similarity !== undefined) {
            summaryHtml += `<strong>🎯 Similarity:</strong> ${Math.round(data.similarity)}%`;
        }
        summaryHtml += `</div>`;
    }
    if (data.chapter) summaryHtml += `<strong>Chapter:</strong> ${data.chapter}<br>`;
    if (data.section) {
        summaryHtml += `<strong>Section:</strong> ${data.section}<br>`;
        if (data.chapter_index !== undefined && data.chapter_index !== null) {
            summaryHtml += `<strong>Chapter Index:</strong> ${data.chapter_index}<br>`;
        }
    }
    summaryText.innerHTML = summaryHtml;

    if (data.english_meaning) {
        summaryText.innerHTML += '<br><br><strong>English Meaning:</strong><br>' + data.english_meaning;
    }
    if (data.theme) {
        summaryText.innerHTML += '<br><br><strong>📌 Theme:</strong> ' + data.theme;
    }
    if (data.moral) {
        summaryText.innerHTML += '<br><br><strong>💡 Moral:</strong> ' + data.moral;
    }
    if (data.author) {
        summaryText.innerHTML += '<br><br><strong>✍️ Author:</strong> ' + data.author;
    }
    if (data.characters && Array.isArray(data.characters) && data.characters.length > 0) {
        summaryText.innerHTML += '<br><br><strong>👥 Characters:</strong> ' + data.characters.join(', ');
    }
    if (data.book_metadata) {
        const meta = data.book_metadata;
        let metaHtml = '<br><br><div style="border-top: 2px solid #ff6b35; padding-top: 10px; margin-top: 10px;">';
        metaHtml += '<strong>📚 Book Information:</strong><br>';
        if (meta.tamil_title) metaHtml += '• Title: ' + meta.tamil_title;
        if (meta.english_title) metaHtml += ' (' + meta.english_title + ')';
        metaHtml += '<br>';
        if (meta.author) metaHtml += '• Author: ' + meta.author + '<br>';
        if (meta.period) metaHtml += '• Period: ' + meta.period + '<br>';
        if (meta.category) metaHtml += '• Category: ' + meta.category;
        metaHtml += '</div>';
        summaryText.innerHTML += metaHtml;
    }

    const sentiment = data.sentiment || 'NEUTRAL';
    const sentimentMap = {
        'POSITIVE': { text: '😊 நேர்மறை (Positive)', class: 'sentiment-positive' },
        'NEGATIVE': { text: '😞 எதிர்மறை (Negative)', class: 'sentiment-negative' },
        'NEUTRAL': { text: '😐 நடுநிலை (Neutral)', class: 'sentiment-neutral' }
    };
    const sentimentInfo = sentimentMap[sentiment] || sentimentMap['NEUTRAL'];
    sentimentBadge.textContent = sentimentInfo.text;
    sentimentBadge.className = 'sentiment-badge ' + sentimentInfo.class;

    sourceBadge.textContent = '📚 திருக்குறள்';
    sourceBadge.style.background = '#ff6b35';

    resultsSection.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

async function analyzeText() {
    const text = tamilInput.value.trim();
    if (!text) {
        showError('உரையை உள்ளிடவும் (Please enter text)');
        return;
    }
    const tamilRegex = /[\u0B80-\u0BFF]/;
    if (!tamilRegex.test(text)) {
        showError('தமிழ் எழுத்துக்கள் இல்லை (No Tamil characters found)');
        return;
    }
    showLoading();
    try {
        const response = await fetch('/analyze', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ text, book: FIXED_BOOK })
        });
        const result = await response.json();
        if (!result.success) {
            showError(result.message || result.error || 'Analysis failed');
        } else {
            displayResults(result);
        }
    } catch (error) {
        console.error('Error:', error);
        showError('பிழை ஏற்பட்டது (An error occurred): ' + error.message);
    }
}

function loadExample(element) {
    const exampleText = element.querySelector('.example-text').textContent;
    tamilInput.value = exampleText;
    updateCharCount();
    tamilInput.scrollIntoView({ behavior: 'smooth', block: 'center' });
    setTimeout(() => analyzeText(), 500);
}

tamilInput.addEventListener('input', updateCharCount);
analyzeBtn.addEventListener('click', analyzeText);
clearBtn.addEventListener('click', clearAll);

tamilInput.addEventListener('keydown', (e) => {
    if (e.ctrlKey && e.key === 'Enter') analyzeText();
});

updateCharCount();
tamilInput.focus();
