// News Credibility Analyzer - Frontend Script
// Helps students identify misinformation and verify news authenticity

async function analyzeNews() {
    const newsInput = document.getElementById('news-input');
    const text = newsInput.value.trim();
    
    if (!text) {
        showError('Please paste a news article or headline to analyze.');
        return;
    }
    
    if (text.length < 10) {
        showError('Please provide more text for accurate analysis (at least a complete sentence).');
        return;
    }
    
    // Hide previous results and errors
    hideResults();
    hideError();
    showLoading();
    
    try {
        const response = await fetch('/predict', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ text: text })
        });
        
        const data = await response.json();
        
        hideLoading();
        
        if (data.error) {
            showError(data.error);
            return;
        }
        
        displayResults(data);
        
    } catch (error) {
        hideLoading();
        showError('An error occurred while analyzing the article. Please try again.');
        console.error('Error:', error);
    }
}

function displayResults(data) {
    const resultSection = document.getElementById('result-section');
    
    // Show result section
    resultSection.classList.remove('hidden');
    
    // Display Risk Banner
    displayRiskBanner(data);
    
    // Display Summary
    displaySummary(data);
    
    // Display Credibility Analysis
    displayCredibilityAnalysis(data);
    
    // Display Verification Tips
    displayVerificationTips(data);
    
    // Scroll to results
    resultSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function displayRiskBanner(data) {
    const riskBanner = document.getElementById('risk-banner');
    const riskLevel = document.getElementById('risk-level');
    const riskMessage = document.getElementById('risk-message');
    
    // Remove existing classes
    riskBanner.className = 'risk-banner';
    
    // Add appropriate class based on risk level
    riskBanner.classList.add(`risk-${data.risk_level.toLowerCase()}`);
    
    // Set icon based on risk level
    const iconMap = {
        'LOW': '✅',
        'MEDIUM': '⚠️',
        'HIGH': '🚨'
    };
    
    riskLevel.textContent = `${iconMap[data.risk_level]} ${data.risk_level} RISK`;
    riskMessage.textContent = data.risk_message;
}

function displaySummary(data) {
    const summaryText = document.getElementById('summary-text');
    const keyPointsList = document.getElementById('key-points-list');
    const keyPointsSection = document.getElementById('key-points');
    
    summaryText.textContent = data.summary;
    
    // Clear and populate key points
    keyPointsList.innerHTML = '';
    if (data.key_points && data.key_points.length > 0) {
        keyPointsSection.classList.remove('hidden');
        data.key_points.forEach(point => {
            const li = document.createElement('li');
            li.textContent = point;
            keyPointsList.appendChild(li);
        });
    } else {
        keyPointsSection.classList.add('hidden');
    }
}

function displayCredibilityAnalysis(data) {
    const predictionBadge = document.getElementById('prediction-badge');
    const fakePercent = document.getElementById('fake-percent');
    const realPercent = document.getElementById('real-percent');
    const fakeBar = document.getElementById('fake-bar');
    const realBar = document.getElementById('real-bar');
    const credibilityScore = document.getElementById('credibility-score');
    const credibilityBar = document.getElementById('credibility-bar');
    const reliabilityValue = document.getElementById('reliability-value');
    
    // Set prediction badge
    predictionBadge.textContent = data.prediction;
    predictionBadge.className = 'badge ' + data.prediction.toLowerCase();
    
    // Animate percentage values
    animateValue(fakePercent, 0, data.fake_percentage, 800, '%');
    animateValue(realPercent, 0, data.real_percentage, 800, '%');
    
    // Animate progress bars
    setTimeout(() => {
        fakeBar.style.width = data.fake_percentage + '%';
        realBar.style.width = data.real_percentage + '%';
    }, 100);
    
    // Display credibility score
    credibilityScore.textContent = `${data.credibility_score}/100`;
    setTimeout(() => {
        credibilityBar.style.width = data.credibility_score + '%';
        // Color the bar based on score
        if (data.credibility_score >= 70) {
            credibilityBar.style.background = 'linear-gradient(90deg, #2ed573, #7bed9f)';
        } else if (data.credibility_score >= 40) {
            credibilityBar.style.background = 'linear-gradient(90deg, #ffa502, #ffbe76)';
        } else {
            credibilityBar.style.background = 'linear-gradient(90deg, #ff4757, #ff6b81)';
        }
    }, 100);
    
    // Display combined reliability score
    animateValue(reliabilityValue, 0, data.combined_reliability, 1000, '%');
    
    // Color reliability score based on value
    setTimeout(() => {
        if (data.combined_reliability >= 70) {
            reliabilityValue.style.color = '#2ed573';
        } else if (data.combined_reliability >= 40) {
            reliabilityValue.style.color = '#ffa502';
        } else {
            reliabilityValue.style.color = '#ff4757';
        }
    }, 100);
    
    // Display warnings
    displayWarnings(data.credibility_analysis);
    
    // Display positive indicators
    displayPositiveIndicators(data.credibility_analysis);
}

function displayWarnings(analysis) {
    const warningsSection = document.getElementById('warnings-section');
    const warningsList = document.getElementById('warnings-list');
    
    warningsList.innerHTML = '';
    
    if (analysis.warnings && analysis.warnings.length > 0) {
        warningsSection.classList.remove('hidden');
        analysis.warnings.forEach(warning => {
            const li = document.createElement('li');
            li.textContent = warning;
            warningsList.appendChild(li);
        });
    } else {
        warningsSection.classList.add('hidden');
    }
}

function displayPositiveIndicators(analysis) {
    const positiveSection = document.getElementById('positive-section');
    const positiveList = document.getElementById('positive-list');
    
    positiveList.innerHTML = '';
    
    if (analysis.positive_indicators && analysis.positive_indicators.length > 0) {
        positiveSection.classList.remove('hidden');
        analysis.positive_indicators.forEach(indicator => {
            const li = document.createElement('li');
            li.textContent = indicator;
            positiveList.appendChild(li);
        });
    } else {
        positiveSection.classList.add('hidden');
    }
}

function displayVerificationTips(data) {
    const tipsList = document.getElementById('tips-list');
    
    tipsList.innerHTML = '';
    
    if (data.verification_tips && data.verification_tips.length > 0) {
        data.verification_tips.forEach(tip => {
            const li = document.createElement('li');
            li.textContent = tip;
            tipsList.appendChild(li);
        });
    }
}

function animateValue(element, start, end, duration, suffix = '') {
    const startTime = performance.now();
    
    function update(currentTime) {
        const elapsed = currentTime - startTime;
        const progress = Math.min(elapsed / duration, 1);
        
        // Easing function for smooth animation
        const easeOutQuart = 1 - Math.pow(1 - progress, 4);
        const current = start + (end - start) * easeOutQuart;
        
        element.textContent = current.toFixed(1) + suffix;
        
        if (progress < 1) {
            requestAnimationFrame(update);
        } else {
            element.textContent = end.toFixed(1) + suffix;
        }
    }
    
    requestAnimationFrame(update);
}

function tryExample(button) {
    const newsInput = document.getElementById('news-input');
    // Get text content but skip the tag
    let text = button.textContent.trim();
    // Remove the "Likely Real" or "Likely Fake" tag if present
    text = text.replace(/^Likely (Real|Fake)\s*/i, '').trim();
    newsInput.value = text;
    newsInput.focus();
    
    // Auto-analyze
    analyzeNews();
}

function showLoading() {
    document.getElementById('loading').classList.remove('hidden');
}

function hideLoading() {
    document.getElementById('loading').classList.add('hidden');
}

function showError(message) {
    const errorDiv = document.getElementById('error-message');
    errorDiv.textContent = message;
    errorDiv.classList.remove('hidden');
}

function hideError() {
    document.getElementById('error-message').classList.add('hidden');
}

function hideResults() {
    document.getElementById('result-section').classList.add('hidden');
}

function resetAnalysis() {
    document.getElementById('news-input').value = '';
    hideResults();
    document.getElementById('news-input').focus();
    window.scrollTo({ top: 0, behavior: 'smooth' });
}

async function showEducationalTips() {
    const modal = document.getElementById('educational-modal');
    
    try {
        const response = await fetch('/educational-tips');
        const tips = await response.json();
        
        // Populate quick checks
        const quickChecksList = document.getElementById('quick-checks');
        quickChecksList.innerHTML = '';
        tips.quick_checks.forEach(check => {
            const li = document.createElement('li');
            li.textContent = check;
            quickChecksList.appendChild(li);
        });
        
        // Populate red flags
        const redFlagsList = document.getElementById('red-flags');
        redFlagsList.innerHTML = '';
        tips.red_flags.forEach(flag => {
            const li = document.createElement('li');
            li.textContent = flag;
            redFlagsList.appendChild(li);
        });
        
        // Populate fact checkers
        const factCheckersList = document.getElementById('fact-checkers');
        factCheckersList.innerHTML = '';
        tips.fact_checking_sites.forEach(site => {
            const li = document.createElement('li');
            const link = document.createElement('a');
            link.href = site.url;
            link.target = '_blank';
            link.rel = 'noopener noreferrer';
            link.textContent = site.name;
            li.appendChild(link);
            factCheckersList.appendChild(li);
        });
        
    } catch (error) {
        console.error('Error loading educational tips:', error);
    }
    
    modal.classList.remove('hidden');
}

function closeModal() {
    document.getElementById('educational-modal').classList.add('hidden');
}

// Allow Enter key to submit (Ctrl+Enter for textarea)
document.getElementById('news-input').addEventListener('keydown', function(e) {
    if (e.key === 'Enter' && e.ctrlKey) {
        analyzeNews();
    }
});

// Close modal on escape key
document.addEventListener('keydown', function(e) {
    if (e.key === 'Escape') {
        closeModal();
    }
});

// Close modal when clicking outside
document.getElementById('educational-modal').addEventListener('click', function(e) {
    if (e.target === this) {
        closeModal();
    }
});

// Focus input on page load
window.addEventListener('load', function() {
    document.getElementById('news-input').focus();
});
