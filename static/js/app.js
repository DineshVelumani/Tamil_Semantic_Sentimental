// Tamil Literature Semantic Analyzer - Frontend Logic (MURIL)

// DOM Elements - Thirukkural
const tamilInput = document.getElementById('tamilInput');
const analyzeBtn = document.getElementById('analyzeBtn');
const clearBtn = document.getElementById('clearBtn');
const charCount = document.getElementById('charCount');

// DOM Elements - Thiruvasagam
const tamilInputThiru = document.getElementById('tamilInputThiru');
const analyzeBtnThiru = document.getElementById('analyzeBtnThiru');
const clearBtnThiru = document.getElementById('clearBtnThiru');
const charCountThiru = document.getElementById('charCountThiru');

// DOM Elements - Book Selection
const bookRadios = document.querySelectorAll('input[name="book"]');
const inputThirukkural = document.getElementById('input-thirukkural');
const inputThiruvasagam = document.getElementById('input-thiruvasagam');

// DOM Elements - Results
const resultsSection = document.getElementById('resultsSection');
const loadingSpinner = document.getElementById('loadingSpinner');
const resultsContent = document.getElementById('resultsContent');
const errorMessage = document.getElementById('errorMessage');

// Result Elements
const resultHeader = document.getElementById('resultHeader');
const resultVerse = document.getElementById('resultVerse');
const verseText = document.getElementById('verseText');
const resultMeaning = document.getElementById('resultMeaning');
const meaningText = document.getElementById('meaningText');
const summaryText = document.getElementById('summaryText');
const sentimentBadge = document.getElementById('sentimentBadge');
const sourceBadge = document.getElementById('sourceBadge');

// Event Listeners - Book Selection
bookRadios.forEach(radio => {
    radio.addEventListener('change', (e) => {
        if (e.target.value === 'thirukkural') {
            inputThirukkural.style.display = 'block';
            inputThiruvasagam.style.display = 'none';
        } else {
            inputThirukkural.style.display = 'none';
            inputThiruvasagam.style.display = 'block';
        }
    });
});

// Event Listeners - Thirukkural
tamilInput.addEventListener('input', () => updateCharCount(tamilInput, charCount));
analyzeBtn.addEventListener('click', analyzeText);
clearBtn.addEventListener('click', () => clearAll(tamilInput, charCount));

// Event Listeners - Thiruvasagam
tamilInputThiru.addEventListener('input', () => updateCharCount(tamilInputThiru, charCountThiru));
analyzeBtnThiru.addEventListener('click', analyzeText);
clearBtnThiru.addEventListener('click', () => clearAll(tamilInputThiru, charCountThiru));

// Enable Enter key to analyze (Ctrl+Enter)
tamilInput.addEventListener('keydown', (e) => {
    if (e.ctrlKey && e.key === 'Enter') {
        analyzeText();
    }
});

tamilInputThiru.addEventListener('keydown', (e) => {
    if (e.ctrlKey && e.key === 'Enter') {
        analyzeText();
    }
});

// Get selected book
function getSelectedBook() {
    const selectedRadio = document.querySelector('input[name="book"]:checked');
    return selectedRadio ? selectedRadio.value : 'thirukkural';
}

// Get current text input based on selected book
function getCurrentTextInput() {
    const book = getSelectedBook();
    return book === 'thirukkural' ? tamilInput : tamilInputThiru;
}

// Update character count
function updateCharCount(inputElement, countElement) {
    const count = inputElement.value.length;
    countElement.textContent = count;
}

// Clear all inputs and results
function clearAll(inputElement, countElement) {
    inputElement.value = '';
    updateCharCount(inputElement, countElement);
    hideResults();
}

// Hide results section
function hideResults() {
    resultsSection.style.display = 'none';
    resultsContent.style.display = 'none';
    errorMessage.style.display = 'none';
}

// Show loading spinner
function showLoading() {
    resultsSection.style.display = 'block';
    loadingSpinner.style.display = 'block';
    resultsContent.style.display = 'none';
    errorMessage.style.display = 'none';
}

// Hide loading spinner
function hideLoading() {
    loadingSpinner.style.display = 'none';
}

// Show error message
function showError(message) {
    hideLoading();
    resultsContent.style.display = 'none';
    errorMessage.style.display = 'block';
    errorMessage.textContent = '❌ ' + message;
}

// Display results
function displayResults(data) {
    hideLoading();
    resultsContent.style.display = 'block';
    errorMessage.style.display = 'none';

    // Header - show book type and verse number
    const bookTitle = data.book_type || 'Tamil Literature';
    const verseNum = data.verse_number || '';
    resultHeader.textContent = `${bookTitle} - பாடல் ${verseNum}`;

    // Verse
    if (data.verse_text) {
        resultVerse.style.display = 'block';
        verseText.textContent = data.verse_text;
    } else {
        resultVerse.style.display = 'none';
    }

    // Meaning
    if (data.meaning) {
        resultMeaning.style.display = 'block';
        meaningText.innerHTML = data.meaning;
    } else {
        resultMeaning.style.display = 'none';
    }

    // Summary - show chapter, section, and search quality metrics
    let summaryHtml = '';
    
    // Add confidence and match quality indicators
    if (data.confidence !== undefined) {
        const conf = Math.round(data.confidence);
        const matchQuality = data.match_quality || 'unknown';
        
        // Color code based on match quality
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
    
    if (data.chapter) {
        summaryHtml += `<strong>Chapter:</strong> ${data.chapter}<br>`;
    }
    if (data.section) {
        summaryHtml += `<strong>Section:</strong> ${data.section}<br>`;
        if (data.chapter_index !== undefined && data.chapter_index !== null) {
            summaryHtml += `<strong>Chapter Index:</strong> ${data.chapter_index}<br>`;
        }
    }
    summaryText.innerHTML = summaryHtml;
    
    // Add English meaning if available (only for Thirukkural)
    if (data.english_meaning && data.source === 'thirukkural') {
        summaryText.innerHTML += '<br><br><strong>English Meaning:</strong><br>' + data.english_meaning;
    }
    
    // Add Theme if available (only for Thirukkural)
    if (data.theme && data.source === 'thirukkural') {
        summaryText.innerHTML += '<br><br><strong>📌 Theme:</strong> ' + data.theme;
    }
    
    // Add Moral if available (only for Thirukkural)
    if (data.moral && data.source === 'thirukkural') {
        summaryText.innerHTML += '<br><br><strong>💡 Moral:</strong> ' + data.moral;
    }
    
    // Add Author if available (only for Thirukkural)
    if (data.author && data.source === 'thirukkural') {
        summaryText.innerHTML += '<br><br><strong>✍️ Author:</strong> ' + data.author;
    }
    
    // Add Characters if available
    if (data.characters && Array.isArray(data.characters) && data.characters.length > 0) {
        summaryText.innerHTML += '<br><br><strong>👥 Characters:</strong> ' + data.characters.join(', ');
    }
    
    // Add Book Metadata if available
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
    
    // Sentiment badge - show only sentiment type
    const sentiment = data.sentiment || 'NEUTRAL';
    const sentimentMap = {
        'POSITIVE': { text: '😊 நேர்மறை (Positive)', class: 'sentiment-positive' },
        'NEGATIVE': { text: '😞 எதிர்மறை (Negative)', class: 'sentiment-negative' },
        'NEUTRAL': { text: '😐 நடுநிலை (Neutral)', class: 'sentiment-neutral' }
    };
    const sentimentInfo = sentimentMap[sentiment] || sentimentMap['NEUTRAL'];
    sentimentBadge.textContent = sentimentInfo.text;
    sentimentBadge.className = 'sentiment-badge ' + sentimentInfo.class;

    // Source badge
    const bookTitlesMap = {
        'thirukkural': 'திருக்குறள்',
        'thiruvasagam': 'திருவாசகம்'
    };
    
    const book = getSelectedBook();
    const bookTitleText = bookTitlesMap[book] || book;
    sourceBadge.textContent = '📚 ' + bookTitleText;
    sourceBadge.style.background = '#ff6b35';

    // Scroll to results
    resultsSection.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

// Get sentiment emoji
function getSentimentEmoji(sentiment) {
    switch (sentiment) {
        case 'POSITIVE':
            return '😊';
        case 'NEGATIVE':
            return '😞';
        case 'NEUTRAL':
            return '😐';
        default:
            return '🤔';
    }
}

// Analyze text
async function analyzeText() {
    const book = getSelectedBook();
    const currentInput = getCurrentTextInput();
    const text = currentInput.value.trim();

    // Validate input
    if (!text) {
        showError('உரையை உள்ளிடவும் (Please enter text)');
        return;
    }

    // Check for Tamil characters
    const tamilRegex = /[\u0B80-\u0BFF]/;
    if (!tamilRegex.test(text)) {
        showError('தமிழ் எழுத்துக்கள் இல்லை (No Tamil characters found)');
        return;
    }

    // Show loading
    showLoading();

    try {
        // Call API with book parameter
        const response = await fetch('/analyze', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ 
                text: text,
                book: book 
            })
        });

        const result = await response.json();

        if (!result.success) {
            showError(result.message || 'Analysis failed');
        } else {
            displayResults(result);
        }
    } catch (error) {
        console.error('Error:', error);
        showError('பிழை ஏற்பட்டது (An error occurred): ' + error.message);
    }
}

// Load example text
function loadExample(element) {
    const exampleText = element.querySelector('.example-text').textContent;
    const currentInput = getCurrentTextInput();
    const currentCount = getSelectedBook() === 'thirukkural' ? charCount : charCountThiru;
    
    currentInput.value = exampleText;
    updateCharCount(currentInput, currentCount);
    
    // Scroll to input
    currentInput.scrollIntoView({ behavior: 'smooth', block: 'center' });
    
    // Optional: Auto-analyze after loading example
    setTimeout(() => {
        analyzeText();
    }, 500);
}

// Check system health on page load
async function checkHealth() {
    try {
        const response = await fetch('/health');
        const data = await response.json();
        
        console.log('System Health:', data);
        
        if (!data.models_loaded) {
            console.warn('⚠️ Models not loaded. Please run setup_models.py');
        }
        
        if (!data.database_loaded) {
            console.warn('⚠️ Database not loaded');
        }
        
        console.log(`📚 Loaded ${data.verse_count} thirukkural verses`);
    } catch (error) {
        console.error('Health check failed:', error);
    }
}

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    console.log('🚀 Tamil Literature Semantic Analyzer (MURIL) initialized');
    console.log('📚 Thirukkural & Thiruvasagam');
    console.log('💡 100% Offline Mode - No Internet Required!');
    
    updateCharCount(tamilInput, charCount);
    updateCharCount(tamilInputThiru, charCountThiru);
    checkHealth();
    
    // Focus on input
    tamilInput.focus();
});

// Keyboard shortcuts info
console.log('⌨️ Keyboard Shortcuts:');
console.log('  Ctrl+Enter: Analyze text');
console.log('  Escape: Clear all');

// ESC key to clear
document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
        const currentInput = getCurrentTextInput();
        const currentCount = getSelectedBook() === 'thirukkural' ? charCount : charCountThiru;
        clearAll(currentInput, currentCount);
    }
});
