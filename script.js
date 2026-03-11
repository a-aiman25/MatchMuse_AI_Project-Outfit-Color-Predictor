// MatchMuse - Complete JavaScript with All Features

// ===== DOM ELEMENTS =====
const pages = {
    home: document.getElementById('home'),
    upload: document.getElementById('upload'),
    skinAnalysis: document.getElementById('skinAnalysis'),
    result: document.getElementById('result')
};

const dropZone = document.getElementById('dropZone');
const fileInput = document.getElementById('fileInput');
const preview = document.getElementById('preview');
const previewContent = document.getElementById('previewContent');
const predictBtn = document.getElementById('predictBtn');
const skinToneSelect = document.getElementById('skinToneSelect');
const genderSelect = document.getElementById('genderSelect');
const garmentTypeSelect = document.getElementById('garmentType');
const themeToggle = document.getElementById('themeToggle');
const methodBtns = document.querySelectorAll('.method-btn');

// Skin analysis elements
const faceDropZone = document.getElementById('faceDropZone');
const faceFileInput = document.getElementById('faceFileInput');
const analyzeSkinBtn = document.getElementById('analyzeSkinBtn');

// Camera elements
const cameraVideo = document.getElementById('cameraVideo');
const cameraCanvas = document.getElementById('cameraCanvas');
const captureBtn = document.getElementById('captureBtn');
const switchCameraBtn = document.getElementById('switchCameraBtn');

// Modal elements
const favoritesModal = document.getElementById('favoritesModal');
const saveFavoriteBtn = document.getElementById('saveFavoriteBtn');
const viewHistoryBtn = document.getElementById('viewHistoryBtn');

// Avatar elements
const maleAvatar = document.getElementById('outfit-svg-male');
const femaleAvatar = document.getElementById('outfit-svg-female');

// ===== STATE =====
let currentFile = null;
let topColors = [];
let currentSkinTone = 'Neutral';
let currentGender = 'Male';
let currentGarment = 'shirt_m';
let cameraStream = null;
let currentCamera = 'environment';
let faceImageFile = null;

// User data
let userFavorites = JSON.parse(localStorage.getItem('matchmuse_favorites') || '[]');
let userHistory = JSON.parse(localStorage.getItem('matchmuse_history') || '[]');

// Skin tone color maps for avatars
const skinToneColors = {
    male: {
        neutral: { 
            head: '#E8D0B3',
            neck: '#D8C0A3', 
            hands: '#E8D0B3',
            label: 'Neutral',
            description: 'Balanced olive/beige undertones'
        },
        warm: { 
            head: '#D4A574',
            neck: '#C49564', 
            hands: '#D4A574',
            label: 'Warm',
            description: 'Golden/peachy/yellow undertones'
        },
        cool: { 
            head: '#F5CAC3',
            neck: '#E5BAB3', 
            hands: '#F5CAC3',
            label: 'Cool',
            description: 'Pink/rosy/red undertones'
        }
    },
    female: {
        neutral: { 
            head: '#F5E1C8',
            neck: '#E5D1B8', 
            hands: '#F5E1C8',
            label: 'Neutral',
            description: 'Balanced olive/beige undertones'
        },
        warm: { 
            head: '#E6B89C',
            neck: '#D6A88C', 
            hands: '#E6B89C',
            label: 'Warm',
            description: 'Golden/peachy/yellow undertones'
        },
        cool: { 
            head: '#FFD6CC',
            neck: '#EFC6BC', 
            hands: '#FFD6CC',
            label: 'Cool',
            description: 'Pink/rosy/red undertones'
        }
    }
};

// ===== INITIALIZATION =====
document.addEventListener('DOMContentLoaded', function() {
    initThemeToggle();
    initNavigation();
    initFileHandling();
    initCamera();
    initSkinAnalysis();
    initModal();
    initMethodSelector();
    loadUserData();
    updateGarmentOptions();
    
    // Initialize avatars
    initAvatars();
    
    // Add auto-scroll indicator
    initAutoScroll();
});

// ===== AVATAR INITIALIZATION =====
function initAvatars() {
    // Start with male avatar visible
    if (maleAvatar) maleAvatar.style.display = 'block';
    if (femaleAvatar) femaleAvatar.style.display = 'none';
}

// ===== THEME TOGGLE =====
function initThemeToggle() {
    if (!themeToggle) return;
    
    const savedTheme = localStorage.getItem('matchmuse_theme');
    if (savedTheme === 'light') {
        document.body.classList.add('light');
        updateThemeIcon(true);
    }
    
    themeToggle.addEventListener('click', () => {
        document.body.classList.toggle('light');
        const isLight = document.body.classList.contains('light');
        
        updateThemeIcon(isLight);
        
        localStorage.setItem('matchmuse_theme', isLight ? 'light' : 'dark');
    });
}

function updateThemeIcon(isLight) {
    if (!themeToggle) return;
    
    themeToggle.innerHTML = isLight 
        ? '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"></path></svg>'
        : '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="5"/><path d="M12 1v2M12 21v2M4.22 4.22l1.42 1.42M18.36 18.36l1.42 1.42M1 12h2M21 12h2M4.22 19.78l1.42-1.42M18.36 5.64l1.42-1.42"/></svg>';
}

// ===== NAVIGATION =====
function initNavigation() {
    genderSelect?.addEventListener('change', () => {
        currentGender = genderSelect.value;
        updateGarmentOptions();
        showCorrectAvatar(currentGender);
    });
    
    garmentTypeSelect?.addEventListener('change', () => {
        currentGarment = garmentTypeSelect.value;
    });
}

function showPage(name) {
    Object.values(pages).forEach(p => {
        if (p) p.classList.remove('active');
    });
    if (pages[name]) {
        pages[name].classList.add('active');
        window.scrollTo({ top: 0, behavior: 'smooth' });
    }
}

function goToHome() {
    stopCamera();
    showPage('home');
}

function goToUpload() {
    stopCamera();
    resetUploadPage();
    showPage('upload');
}

function goToSkinAnalysis() {
    stopCamera();
    faceImageFile = null;
    const facePreview = document.getElementById('facePreview');
    if (facePreview) {
        facePreview.innerHTML = '';
        facePreview.classList.add('hidden');
    }
    if (faceDropZone) {
        faceDropZone.style.opacity = '1';
    }
    analyzeSkinBtn.disabled = true;
    
    const analysisResults = document.getElementById('analysisResults');
    if (analysisResults) {
        analysisResults.innerHTML = '';
        analysisResults.classList.add('hidden');
    }
    
    showPage('skinAnalysis');
}

function goToResult() {
    showPage('result');
}

function updateGarmentOptions() {
    if (!genderSelect || !garmentTypeSelect) return;
    
    const gender = genderSelect.value;
    
    if (gender === 'Male') {
        garmentTypeSelect.value = 'shirt_m';
    } else {
        garmentTypeSelect.value = 'shirt_f';
    }
}

// ===== METHOD SELECTOR =====
function initMethodSelector() {
    methodBtns.forEach(btn => {
        btn.addEventListener('click', function() {
            const method = this.dataset.method;
            selectMethod(method);
        });
    });
}

function selectMethod(method) {
    methodBtns.forEach(btn => btn.classList.remove('active'));
    event.target.classList.add('active');
    
    document.getElementById('dropZone')?.classList.add('hidden');
    document.getElementById('cameraPreview')?.classList.add('hidden');
    
    switch(method) {
        case 'upload':
            document.getElementById('dropZone')?.classList.remove('hidden');
            stopCamera();
            break;
        case 'camera':
            document.getElementById('cameraPreview')?.classList.remove('hidden');
            startCamera();
            break;
    }
}

// ===== FILE HANDLING =====
function initFileHandling() {
    if (!dropZone || !fileInput) return;
    
    ['dragenter', 'dragover'].forEach(eventName => {
        dropZone.addEventListener(eventName, (e) => {
            e.preventDefault();
            dropZone.classList.add('dragover');
        });
    });

    ['dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, (e) => {
            e.preventDefault();
            dropZone.classList.remove('dragover');
        });
    });

    dropZone.addEventListener('drop', (e) => {
        const file = e.dataTransfer.files[0];
        if (file) handleFile(file);
    });

    dropZone.addEventListener('click', () => fileInput.click());

    fileInput.addEventListener('change', () => {
        if (fileInput.files[0]) handleFile(fileInput.files[0]);
    });

    predictBtn?.addEventListener('click', predictColors);
}

function handleFile(file) {
    if (!file.type.startsWith('image/')) {
        showNotification('⚠️ Please select an image file (JPG, PNG, etc.)', 'error');
        return;
    }
    
    if (file.size > 10 * 1024 * 1024) {
        showNotification('⚠️ File size must be less than 10MB', 'error');
        return;
    }
    
    currentFile = file;
    const url = URL.createObjectURL(file);
    
    previewContent.innerHTML = `<img src="${url}" alt="Preview">`;
    preview.classList.remove('hidden');
    dropZone.classList.add('hidden');
    predictBtn.disabled = false;
}

function removeImage() {
    currentFile = null;
    previewContent.innerHTML = '';
    preview.classList.add('hidden');
    dropZone.classList.remove('hidden');
    predictBtn.disabled = true;
    fileInput.value = '';
}

function resetUploadPage() {
    currentFile = null;
    topColors = [];
    
    if (previewContent) previewContent.innerHTML = '';
    if (preview) preview.classList.add('hidden');
    if (dropZone) dropZone.classList.remove('hidden');
    if (predictBtn) predictBtn.disabled = true;
    
    document.getElementById('cameraPreview')?.classList.add('hidden');
    
    selectMethod('upload');
}

// ===== CAMERA FUNCTIONS =====
function initCamera() {
    if (!captureBtn || !switchCameraBtn) return;
    
    captureBtn.addEventListener('click', capturePhoto);
    switchCameraBtn.addEventListener('click', switchCamera);
}

async function startCamera() {
    try {
        stopCamera();
        
        const constraints = {
            video: {
                facingMode: currentCamera,
                width: { ideal: 1280 },
                height: { ideal: 720 }
            }
        };
        
        cameraStream = await navigator.mediaDevices.getUserMedia(constraints);
        cameraVideo.srcObject = cameraStream;
        captureBtn.disabled = false;
    } catch (error) {
        console.error('Error accessing camera:', error);
        showNotification('Unable to access camera. Please check permissions.', 'error');
    }
}

function stopCamera() {
    if (cameraStream) {
        cameraStream.getTracks().forEach(track => track.stop());
        cameraStream = null;
    }
    if (cameraVideo) cameraVideo.srcObject = null;
}

async function switchCamera() {
    currentCamera = currentCamera === 'environment' ? 'user' : 'environment';
    stopCamera();
    await startCamera();
}

function capturePhoto() {
    if (!cameraVideo || !cameraCanvas) return;
    
    const context = cameraCanvas.getContext('2d');
    cameraCanvas.width = cameraVideo.videoWidth;
    cameraCanvas.height = cameraVideo.videoHeight;
    context.drawImage(cameraVideo, 0, 0);
    
    cameraCanvas.toBlob(function(blob) {
        const file = new File([blob], 'camera-photo.jpg', { type: 'image/jpeg' });
        handleFile(file);
        document.getElementById('cameraPreview').classList.add('hidden');
        document.getElementById('preview').classList.remove('hidden');
        stopCamera();
    }, 'image/jpeg');
}

// ===== SKIN TONE ANALYSIS =====
function initSkinAnalysis() {
    if (!faceDropZone || !faceFileInput || !analyzeSkinBtn) return;
    
    faceDropZone.addEventListener('click', () => faceFileInput.click());
    
    ['dragover', 'dragenter'].forEach(eventName => {
        faceDropZone.addEventListener(eventName, (e) => {
            e.preventDefault();
            faceDropZone.classList.add('dragover');
        });
    });
    
    ['dragleave', 'drop'].forEach(eventName => {
        faceDropZone.addEventListener(eventName, (e) => {
            e.preventDefault();
            faceDropZone.classList.remove('dragover');
        });
    });
    
    faceDropZone.addEventListener('drop', (e) => {
        const file = e.dataTransfer.files[0];
        handleFaceFile(file);
    });
    
    faceFileInput.addEventListener('change', () => {
        if (faceFileInput.files[0]) handleFaceFile(faceFileInput.files[0]);
    });
    
    analyzeSkinBtn.addEventListener('click', analyzeSkinTone);
}

function handleFaceFile(file) {
    if (!file.type.startsWith('image/')) {
        showNotification('Please select an image file', 'error');
        return;
    }
    
    faceImageFile = file;
    const url = URL.createObjectURL(file);
    const facePreview = document.getElementById('facePreview');
    
    if (facePreview) {
        facePreview.innerHTML = '';
        
        const img = document.createElement('img');
        img.src = url;
        img.alt = 'Face preview';
        img.style.maxWidth = '100%';
        img.style.maxHeight = '180px';
        img.style.objectFit = 'cover';
        img.style.borderRadius = '12px';
        img.style.border = '2px solid hsl(25, 90%, 55%)';
        
        facePreview.appendChild(img);
        facePreview.classList.remove('hidden');
        
        faceDropZone.style.opacity = '0.3';
    }
    
    analyzeSkinBtn.disabled = false;
}

async function analyzeSkinTone() {
    if (!faceImageFile) {
        showNotification('Please upload a face photo first', 'error');
        return;
    }
    
    analyzeSkinBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Analyzing...';
    analyzeSkinBtn.disabled = true;
    
    const formData = new FormData();
    formData.append('face_image', faceImageFile);
    
    try {
        const response = await fetch('/advanced_skin_tone_analysis', {
            method: 'POST',
            body: formData
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        
        if (data.status === 'success') {
            displaySkinAnalysisResults(data);
            showNotification('Skin tone analysis complete!', 'success');
        } else {
            throw new Error(data.error || 'Unknown error');
        }
    } catch (error) {
        console.error('Skin analysis error:', error);
        showNotification('Error analyzing skin tone. Using default values.', 'error');
        
        displaySkinAnalysisResults({
            skin_tone: {
                category: "Neutral",
                color: "#E8D0B3",
                description: "Balanced olive/beige undertones"
            }
        });
    } finally {
        analyzeSkinBtn.innerHTML = '<i class="fas fa-user-md"></i> Analyze Skin Tone';
        analyzeSkinBtn.disabled = false;
    }
}

function displaySkinAnalysisResults(data) {
    const skinTone = data.skin_tone;
    
    let skinColor = '#E8D0B3';
    let description = "Balanced olive/beige undertones";
    
    if (skinTone.category === 'Warm') {
        skinColor = currentGender === 'Male' ? '#D4A574' : '#E6B89C';
        description = "Golden/peachy/yellow undertones";
    } else if (skinTone.category === 'Cool') {
        skinColor = currentGender === 'Male' ? '#F5CAC3' : '#FFD6CC';
        description = "Pink/rosy/red undertones";
    }
    
    if (skinToneSelect) skinToneSelect.value = skinTone.category;
    
    currentSkinTone = skinTone.category;
    
    const analysisResults = document.getElementById('analysisResults');
    if (analysisResults) {
        analysisResults.innerHTML = `
            <div class="result-card">
                <h4><i class="fas fa-check-circle" style="color: var(--primary);"></i> Analysis Complete!</h4>
                <div style="margin: 1.5rem 0; padding: 1rem; background: hsla(25, 90%, 55%, 0.1); border-radius: var(--radius-lg);">
                    <p><strong>Your skin tone:</strong> <span style="color: ${skinColor}; font-weight: bold;">${skinTone.category}</span></p>
                    <p><strong>Undertone:</strong> ${description}</p>
                </div>
                <div style="text-align: center; margin-top: 1.5rem;">
                    <div class="color-preview-large" style="background-color: ${skinColor}; margin: 1rem auto; width: 100px; height: 100px; border: 3px solid ${skinColor}88;"></div>
                    <p class="color-hex">${skinColor}</p>
                </div>
                <p style="margin-top: 1rem; font-size: 0.9rem; color: var(--muted-foreground);">
                    <i class="fas fa-lightbulb"></i> Your settings have been automatically updated!
                </p>
            </div>
        `;
        analysisResults.classList.remove('hidden');
        
        analysisResults.scrollIntoView({ 
            behavior: 'smooth', 
            block: 'center' 
        });
    }
    
    showNotification(`Skin tone detected: ${skinTone.category}`, 'success');
}

// ===== PREDICTION =====
async function predictColors() {
    if (!currentFile) {
        showNotification('Please upload an image first', 'error');
        return;
    }

    predictBtn.disabled = true;
    predictBtn.innerHTML = `
        <div class="spinner"></div>
        <span>Analyzing...</span>
    `;

    goToResult();

    const paletteContainer = document.getElementById('palette-container');
    if (paletteContainer) {
        paletteContainer.innerHTML = '<div class="spinner"></div>';
    }

    const skinTone = skinToneSelect?.value || 'Neutral';
    const gender = genderSelect?.value || 'Male';
    const garmentType = garmentTypeSelect?.value || 'shirt_m';
    
    currentSkinTone = skinTone;
    currentGender = gender;
    currentGarment = garmentType;

    const formData = new FormData();
    formData.append('outfit_image', currentFile);
    formData.append('skin_tone_category', skinTone);
    formData.append('gender', gender);
    formData.append('garment_type', garmentType);

    try {
        const response = await fetch('/predict_outfit', {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        const data = await response.json();
        
        if (data.error) {
            throw new Error(data.error);
        }

        displayResults(data);
        saveToHistory(data);

    } catch (error) {
        console.error('Prediction error:', error);
        showNotification(`Error: ${error.message}`, 'error');
        
        showFallbackResults();
    } finally {
        predictBtn.disabled = false;
        predictBtn.innerHTML = `
            <i class="fas fa-magic"></i>
            <span>Analyze & Get Suggestions</span>
        `;
    }
}

function displayResults(data) {
    if (!data) return;
    
    const garmentBadge = document.getElementById('garmentBadge');
    const skinToneBadge = document.getElementById('skinToneBadge');
    const genderBadge = document.getElementById('genderBadge');
    
    if (garmentBadge) garmentBadge.textContent = data.garment_name || 'Garment';
    if (skinToneBadge) skinToneBadge.textContent = data.skin_tone_category || 'Neutral';
    if (genderBadge) genderBadge.textContent = data.gender || 'Male';
    
    const resultImg = document.getElementById('resultImg');
    if (resultImg && currentFile) {
        resultImg.src = URL.createObjectURL(currentFile);
    }
    
    topColors = data.top_colors || [];
    
    displayTopColors(topColors, data.selected_color);
    
    displayPalette(data.suggestions, data.selected_color, data.skin_tone_category);
    
    updateResultDescriptions(data);
    
    updateAvatar(data.selected_color, data.suggestions, data.gender, data.garment_type);
    
    showCorrectAvatar(data.gender);
    
    window.currentResultData = data;
}

function showFallbackResults() {
    const fallbackColors = ['#4ECDC4', '#FFD166', '#06D6A0', '#118AB2'];
    const baseColor = '#E85D04';
    
    displayPalette(fallbackColors, baseColor, 'Neutral');
    
    updateAvatar(baseColor, fallbackColors, currentGender, currentGarment);
    showCorrectAvatar(currentGender);
    
    showNotification('Using color theory recommendations', 'info');
}

function updateResultDescriptions(data) {
    const currentGarmentTitle = document.getElementById('currentGarmentTitle');
    const suggestedGarmentTitle = document.getElementById('suggestedGarmentTitle');
    const resultDescription = document.getElementById('resultDescription');
    const colorLabel = document.getElementById('colorLabel');
    const paletteHint = document.getElementById('paletteHint');
    
    const garmentName = data.garment_name || 'Garment';
    const suggestionFor = data.suggestion_for || 'Matching Colors';
    
    if (currentGarmentTitle) currentGarmentTitle.textContent = `Your ${garmentName} Color`;
    if (suggestedGarmentTitle) suggestedGarmentTitle.textContent = `${suggestionFor} Suggestions`;
    if (resultDescription) resultDescription.textContent = 'Personalized color recommendations based on your outfit and skin tone';
    if (colorLabel) colorLabel.textContent = `Your ${garmentName} color`;
    if (paletteHint) paletteHint.textContent = '💡 Click any color to preview it on the avatar';
}

function displayTopColors(colors, selectedColor) {
    const grid = document.getElementById('topColorsGrid');
    const card = document.getElementById('dominantColorsCard');
    
    if (!grid || !card) return;
    
    grid.innerHTML = '';
    card.style.display = 'block';

    colors.forEach(hex => {
        const swatch = document.createElement('div');
        swatch.className = 'color-swatch';
        swatch.style.backgroundColor = hex;
        swatch.dataset.hex = hex;
        swatch.title = `Click to use ${hex} as base color`;
        
        if (hex === selectedColor) {
            swatch.style.borderColor = 'hsl(25, 90%, 55%)';
            swatch.style.borderWidth = '4px';
            swatch.style.transform = 'scale(1.1)';
        }

        swatch.addEventListener('click', () => regeneratePalette(hex));
        grid.appendChild(swatch);
    });
}

async function regeneratePalette(baseHex) {
    if (!currentFile) return;
    
    document.querySelectorAll('#topColorsGrid .color-swatch').forEach(s => {
        s.style.borderColor = 'hsla(25, 90%, 55%, 0.2)';
        s.style.borderWidth = '2px';
        s.style.transform = 'scale(1)';
    });
    
    const selectedSwatch = document.querySelector(`#topColorsGrid [data-hex="${baseHex}"]`);
    if (selectedSwatch) {
        selectedSwatch.style.borderColor = 'hsl(25, 90%, 55%)';
        selectedSwatch.style.borderWidth = '4px';
        selectedSwatch.style.transform = 'scale(1.1)';
    }

    const paletteContainer = document.getElementById('palette-container');
    if (paletteContainer) {
        paletteContainer.innerHTML = '<div class="spinner"></div>';
    }

    try {
        const formData = new FormData();
        formData.append('outfit_image', currentFile);
        formData.append('skin_tone_category', currentSkinTone);
        formData.append('gender', currentGender);
        formData.append('garment_type', currentGarment);
        formData.append('selected_color', baseHex);

        const response = await fetch('/predict_outfit', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (data.error) {
            throw new Error(data.error);
        }

        displayPalette(data.suggestions, baseHex, data.skin_tone_category);
        
        updateAvatar(baseHex, data.suggestions, currentGender, currentGarment);

    } catch (error) {
        console.error('Error regenerating palette:', error);
        showNotification(`Error regenerating palette`, 'error');
    }
}

function displayPalette(suggestions, baseHex, skinTone) {
    const baseColorDisplay = document.getElementById('baseColorDisplay');
    const baseColorHex = document.getElementById('baseColorHex');
    const skinToneResult = document.getElementById('skinToneResult');
    
    if (baseColorDisplay) baseColorDisplay.style.backgroundColor = baseHex;
    if (baseColorHex) baseColorHex.textContent = baseHex;
    if (skinToneResult) skinToneResult.textContent = skinTone;

    const container = document.getElementById('palette-container');
    if (!container) return;
    
    container.innerHTML = '';

    suggestions.forEach((hex, index) => {
        const swatch = document.createElement('div');
        swatch.className = 'color-swatch';
        swatch.style.backgroundColor = hex;
        swatch.dataset.hex = hex;
        swatch.title = `Click to preview ${hex}`;

        swatch.addEventListener('click', () => {
            autoScrollToAvatar();
            
            updateAvatarPart(hex, index);
            
            document.querySelectorAll('#palette-container .color-swatch').forEach(s => {
                s.style.borderColor = 'hsla(25, 90%, 55%, 0.2)';
                s.style.borderWidth = '2px';
            });
            swatch.style.borderColor = 'hsl(25, 90%, 55%)';
            swatch.style.borderWidth = '4px';

            copyToClipboard(hex, swatch);
        });

        container.appendChild(swatch);

        swatch.style.opacity = '0';
        swatch.style.transform = 'translateY(20px)';
        setTimeout(() => {
            swatch.style.transition = 'all 0.5s cubic-bezier(0.4, 0, 0.2, 1)';
            swatch.style.opacity = '1';
            swatch.style.transform = 'translateY(0)';
        }, index * 100);
    });
}

// ===== AVATAR FUNCTIONS =====
function showCorrectAvatar(gender) {
    if (!maleAvatar || !femaleAvatar) return;
    
    if (gender === 'Male') {
        maleAvatar.style.display = 'block';
        femaleAvatar.style.display = 'none';
    } else {
        maleAvatar.style.display = 'none';
        femaleAvatar.style.display = 'block';
    }
}

function updateAvatar(baseColor, suggestions, gender, garment) {
    const suffix = gender === 'Male' ? '-male' : '-female';
    
    // Handle abaya case with enhanced avatar
    if (garment === 'abaya_f' && gender === 'Female') {
        const abayaGroup = document.getElementById('abaya-female');
        
        // Hide regular clothing and arms (but keep FACE AND NECK visible)
        const regularElements = ['svg-top-female', 'svg-bottom-female', 
                                'svg-arm-left-female', 'svg-arm-right-female',
                                'svg-hand-l-female', 'svg-hand-r-female',
                                'svg-shoe-left-female', 'svg-shoe-right-female'];
        
        regularElements.forEach(id => {
            const element = document.getElementById(id);
            if (element) {
                element.style.opacity = '0';
                element.style.pointerEvents = 'none';
            }
        });
        
        // Hide hair (since it's covered by hijab)
        const hairElements = document.querySelectorAll('#outfit-svg-female ellipse[cx="100"][cy="45"], #outfit-svg-female path[stroke="#8B4513"]');
        hairElements.forEach(el => {
            el.style.opacity = '0';
            el.style.pointerEvents = 'none';
        });
        
        // Show enhanced abaya
        if (abayaGroup) {
            abayaGroup.style.opacity = '1';
            abayaGroup.style.pointerEvents = 'auto';
            
            // Set abaya body color to base color
            const abayaBody = document.getElementById('abaya-body');
            const abayaSleeveLeft = document.getElementById('abaya-sleeve-left');
            const abayaSleeveRight = document.getElementById('abaya-sleeve-right');
            const abayaPantLeft = document.getElementById('abaya-pant-left');
            const abayaPantRight = document.getElementById('abaya-pant-right');
            const abayaShoeLeft = document.getElementById('abaya-shoe-left');
            const abayaShoeRight = document.getElementById('abaya-shoe-right');
            
            if (abayaBody) abayaBody.setAttribute('fill', baseColor);
            if (abayaSleeveLeft) abayaSleeveLeft.setAttribute('fill', baseColor);
            if (abayaSleeveRight) abayaSleeveRight.setAttribute('fill', baseColor);
            if (abayaPantLeft) abayaPantLeft.setAttribute('fill', baseColor);
            if (abayaPantRight) abayaPantRight.setAttribute('fill', baseColor);
            if (abayaShoeLeft) abayaShoeLeft.setAttribute('fill', baseColor);
            if (abayaShoeRight) abayaShoeRight.setAttribute('fill', baseColor);
            
            // Set hijab/scarf to first suggestion color
            const hijabMain = document.getElementById('hijab-main');
            const hijabSideLeft = document.getElementById('hijab-side-left');
            const hijabSideRight = document.getElementById('hijab-side-right');
            const hijabChest = document.getElementById('hijab-chest');
            
            if (hijabMain && suggestions && suggestions.length > 0) {
                hijabMain.setAttribute('fill', suggestions[0]);
                hijabSideLeft.setAttribute('fill', suggestions[0]);
                hijabSideRight.setAttribute('fill', suggestions[0]);
                hijabChest.setAttribute('fill', suggestions[0]);
            }
        }
        
        // Apply skin tone for head, neck, and abaya hands
        applySkinTone(gender, suffix);
        
        // Update skin tone badge
        const skinToneBadge = document.getElementById('skinToneBadge');
        if (skinToneBadge) {
            skinToneBadge.textContent = currentSkinTone;
            if (currentSkinTone === 'Warm') {
                skinToneBadge.style.background = 'linear-gradient(135deg, #E6B89C 0%, #C6987C 100%)';
            } else if (currentSkinTone === 'Cool') {
                skinToneBadge.style.background = 'linear-gradient(135deg, #FFD6CC 0%, #DFB6BC 100%)';
            } else {
                skinToneBadge.style.background = 'linear-gradient(135deg, #F5E1C8 0%, #D5C1A8 100%)';
            }
        }
        
        return;
    }
    
    // REGULAR CLOTHING (not abaya) - ORIGINAL CODE
    // Show regular clothing (reset opacities)
    const regularElements = ['svg-top-female', 'svg-bottom-female', 
                            'svg-arm-left-female', 'svg-arm-right-female',
                            'svg-hand-l-female', 'svg-hand-r-female',
                            'svg-shoe-left-female', 'svg-shoe-right-female'];
    
    regularElements.forEach(id => {
        const element = document.getElementById(id);
        if (element) {
            element.style.opacity = '1';
            element.style.pointerEvents = 'auto';
        }
    });
    
    // Show hair (since it's not covered by hijab)
    const hairElements = document.querySelectorAll('#outfit-svg-female ellipse[cx="100"][cy="45"], #outfit-svg-female path[stroke="#8B4513"]');
    hairElements.forEach(el => {
        el.style.opacity = '1';
        el.style.pointerEvents = 'auto';
    });
    
    // Hide abaya
    const abayaGroup = document.getElementById('abaya-female');
    if (abayaGroup) {
        abayaGroup.style.opacity = '0';
        abayaGroup.style.pointerEvents = 'none';
    }
    
    // Get arm elements
    const leftArm = document.getElementById('svg-arm-left' + suffix);
    const rightArm = document.getElementById('svg-arm-right' + suffix);
    
    // Get clothing elements
    const topElement = document.getElementById('svg-top' + suffix);
    const bottomElement = document.getElementById('svg-bottom' + suffix);
    
    // ALWAYS set arms to match shirt color
    let shirtColor = baseColor; // Default to base color
    
    if (garment.includes('shirt') || garment.includes('jacket')) {
        // If garment is shirt/jacket, shirt is base color
        shirtColor = baseColor;
        if (topElement) topElement.setAttribute('fill', baseColor);
        if (bottomElement && suggestions && suggestions.length > 0) {
            bottomElement.setAttribute('fill', suggestions[0]);
        }
    } else if (garment.includes('pants') || garment.includes('skirt')) {
        // If garment is pants/skirt, shirt is first suggestion
        shirtColor = suggestions && suggestions.length > 0 ? suggestions[0] : baseColor;
        if (bottomElement) bottomElement.setAttribute('fill', baseColor);
        if (topElement && suggestions && suggestions.length > 0) {
            topElement.setAttribute('fill', suggestions[0]);
        }
    }
    
    // ARMS ALWAYS MATCH SHIRT COLOR
    if (leftArm) leftArm.setAttribute('fill', shirtColor);
    if (rightArm) rightArm.setAttribute('fill', shirtColor);
    
    // Apply skin tone
    applySkinTone(gender, suffix);
    
    // Update skin tone badge
    const skinToneBadge = document.getElementById('skinToneBadge');
    if (skinToneBadge) {
        skinToneBadge.textContent = currentSkinTone;
        if (currentSkinTone === 'Warm') {
            skinToneBadge.style.background = 'linear-gradient(135deg, #D4A574 0%, #B89564 100%)';
        } else if (currentSkinTone === 'Cool') {
            skinToneBadge.style.background = 'linear-gradient(135deg, #F5CAC3 0%, #D5AAA3 100%)';
        } else {
            skinToneBadge.style.background = 'linear-gradient(135deg, #E8D0B3 0%, #C8B093 100%)';
        }
    }
}

function applySkinTone(gender, suffix) {
    const skinTone = currentSkinTone || 'Neutral';
    const skinCategory = skinTone.toLowerCase();
    const genderKey = gender.toLowerCase();
    
    const skin = skinToneColors[genderKey]?.[skinCategory] || skinToneColors[genderKey]?.neutral || skinToneColors.male.neutral;

    // Apply to regular head and neck (always visible)
    const head = document.getElementById('svg-head' + suffix);
    const neck = document.getElementById('svg-neck' + suffix);
    
    if (head) {
        head.setAttribute('fill', skin.head);
        head.style.animation = 'pulse 1s ease';
    }
    if (neck) neck.setAttribute('fill', skin.neck);
    
    // Apply to regular hands if visible
    const leftHand = document.getElementById('svg-hand-l' + suffix);
    const rightHand = document.getElementById('svg-hand-r' + suffix);
    if (leftHand && leftHand.style.opacity !== '0') leftHand.setAttribute('fill', skin.hands);
    if (rightHand && rightHand.style.opacity !== '0') rightHand.setAttribute('fill', skin.hands);
    
    // Apply to abaya face cutout and hands if abaya is visible
    const abayaGroup = document.getElementById('abaya-female');
    if (abayaGroup && abayaGroup.style.opacity === '1') {
        const abayaFaceCutout = document.getElementById('abaya-face-cutout');
        const abayaNeckCutout = document.getElementById('abaya-neck-cutout');
        const abayaHandLeft = document.getElementById('abaya-hand-left');
        const abayaHandRight = document.getElementById('abaya-hand-right');
        
        if (abayaFaceCutout) abayaFaceCutout.setAttribute('fill', skin.head);
        if (abayaNeckCutout) abayaNeckCutout.setAttribute('fill', skin.neck);
        if (abayaHandLeft) abayaHandLeft.setAttribute('fill', skin.hands);
        if (abayaHandRight) abayaHandRight.setAttribute('fill', skin.hands);
    }
    
    setTimeout(() => {
        if (head) head.style.animation = '';
    }, 1000);
}

function updateAvatarPart(color, index) {
    const gender = currentGender;
    
    // Handle abaya hijab color
    if (currentGarment === 'abaya_f' && gender === 'Female') {
        const hijabMain = document.getElementById('hijab-main');
        const hijabSideLeft = document.getElementById('hijab-side-left');
        const hijabSideRight = document.getElementById('hijab-side-right');
        const hijabChest = document.getElementById('hijab-chest');
        
        if (hijabMain) {
            hijabMain.setAttribute('fill', color);
            hijabMain.style.animation = 'pulse 1s ease';
        }
        if (hijabSideLeft) hijabSideLeft.setAttribute('fill', color);
        if (hijabSideRight) hijabSideRight.setAttribute('fill', color);
        if (hijabChest) hijabChest.setAttribute('fill', color);
        
        setTimeout(() => {
            if (hijabMain) hijabMain.style.animation = '';
        }, 1000);
        return;
    }
    
    // For regular clothing (same as before)
    const suffix = gender === 'Male' ? '-male' : '-female';
    
    // Get arm elements
    const leftArm = document.getElementById('svg-arm-left' + suffix);
    const rightArm = document.getElementById('svg-arm-right' + suffix);
    const topElement = document.getElementById('svg-top' + suffix);
    const bottomElement = document.getElementById('svg-bottom' + suffix);
    
    // Get current shirt color from displayed hex value
    const baseColorHex = document.getElementById('baseColorHex');
    const shirtColor = baseColorHex ? baseColorHex.textContent : '#E85D04';
    
    if (currentGarment.includes('shirt') || currentGarment.includes('jacket')) {
        // Clicking colors changes pants (bottom) - arms stay as shirt color
        if (bottomElement) {
            bottomElement.setAttribute('fill', color);
            bottomElement.style.animation = 'pulse 1s ease';
            setTimeout(() => {
                bottomElement.style.animation = '';
            }, 1000);
        }
        // Arms should ALWAYS match shirt color (base color)
        if (leftArm && rightArm) {
            leftArm.setAttribute('fill', shirtColor);
            rightArm.setAttribute('fill', shirtColor);
        }
        
    } else if (currentGarment.includes('pants') || currentGarment.includes('skirt')) {
        // Clicking colors changes shirt (top) - arms update to match new shirt color
        if (topElement) {
            topElement.setAttribute('fill', color);
            topElement.style.animation = 'pulse 1s ease';
            setTimeout(() => {
                topElement.style.animation = '';
            }, 1000);
        }
        // Arms should match the NEW shirt color
        if (leftArm && rightArm) {
            leftArm.setAttribute('fill', color);
            rightArm.setAttribute('fill', color);
            leftArm.style.animation = 'pulse 1s ease';
            rightArm.style.animation = 'pulse 1s ease';
            setTimeout(() => {
                leftArm.style.animation = '';
                rightArm.style.animation = '';
            }, 1000);
        }
    }
}

// ===== AUTO-SCROLL FEATURE =====
function initAutoScroll() {
    setTimeout(() => {
        const avatarWrapper = document.querySelector('.avatar-wrapper');
        if (avatarWrapper && !avatarWrapper.querySelector('.scroll-indicator')) {
            const scrollIndicator = document.createElement('div');
            scrollIndicator.className = 'scroll-indicator';
            scrollIndicator.innerHTML = `
                <i class="fas fa-chevron-down"></i>
                <span>Click colors to preview on avatar</span>
            `;
            avatarWrapper.appendChild(scrollIndicator);
        }
    }, 2000);
}

function autoScrollToAvatar() {
    const avatarWrapper = document.querySelector('.avatar-wrapper');
    if (avatarWrapper) {
        avatarWrapper.scrollIntoView({ 
            behavior: 'smooth', 
            block: 'center' 
        });
        
        avatarWrapper.style.boxShadow = '0 0 30px hsla(25, 90%, 55%, 0.4)';
        avatarWrapper.style.transition = 'box-shadow 0.5s ease';
        
        const avatarSvg = document.querySelector('.avatar-svg[style*="display: block"]');
        if (avatarSvg) {
            avatarSvg.style.animation = 'pulse 1s ease';
            setTimeout(() => {
                avatarSvg.style.animation = '';
            }, 1000);
        }
        
        setTimeout(() => {
            avatarWrapper.style.boxShadow = 'none';
        }, 2000);
    }
}

// ===== MODAL (HISTORY/FAVORITES) =====
function initModal() {
    if (!favoritesModal || !saveFavoriteBtn || !viewHistoryBtn) return;
    
    saveFavoriteBtn.addEventListener('click', saveCurrentPalette);
    viewHistoryBtn.addEventListener('click', showFavoritesModal);
    
    favoritesModal.addEventListener('click', (e) => {
        if (e.target === favoritesModal) {
            closeModal();
        }
    });
    
    const tabButtons = favoritesModal.querySelectorAll('.tab-btn');
    tabButtons.forEach(btn => {
        btn.addEventListener('click', function() {
            const tab = this.dataset.tab;
            switchTab(tab);
        });
    });
    
    const closeBtn = favoritesModal.querySelector('.close-modal');
    if (closeBtn) {
        closeBtn.addEventListener('click', closeModal);
    }
}

function showFavoritesModal() {
    if (!favoritesModal) return;
    
    favoritesModal.classList.add('active');
    loadFavoritesList();
    loadHistoryList();
    switchTab('favorites');
}

function closeModal() {
    if (favoritesModal) {
        favoritesModal.classList.remove('active');
    }
}

function switchTab(tabName) {
    const tabButtons = document.querySelectorAll('.tab-btn');
    tabButtons.forEach(btn => {
        btn.classList.remove('active');
        if (btn.dataset.tab === tabName) {
            btn.classList.add('active');
        }
    });
    
    const tabContents = document.querySelectorAll('.tab-content');
    tabContents.forEach(content => {
        content.classList.remove('active');
        if (content.id === `${tabName}Tab`) {
            content.classList.add('active');
        }
    });
}

function saveCurrentPalette() {
    if (!window.currentResultData) {
        showNotification('No palette to save', 'error');
        return;
    }
    
    const name = prompt('Enter a name for this palette:', 
        `Palette ${new Date().toLocaleDateString()}`);
    
    if (!name) return;
    
    const favoriteData = {
        id: Date.now(),
        name: name,
        timestamp: new Date().toISOString(),
        base_color: window.currentResultData.selected_color,
        suggestions: window.currentResultData.suggestions,
        skin_tone: window.currentResultData.skin_tone_category,
        garment_type: window.currentResultData.garment_type,
        gender: window.currentResultData.gender
    };
    
    userFavorites.push(favoriteData);
    saveUserData();
    
    showNotification('Palette saved to favorites!', 'success');
}

function saveToHistory(data) {
    if (!data) return;
    
    const historyEntry = {
        id: Date.now(),
        timestamp: new Date().toISOString(),
        base_color: data.selected_color,
        suggestions: data.suggestions,
        skin_tone: data.skin_tone_category,
        garment_type: data.garment_type,
        gender: data.gender
    };
    
    userHistory.unshift(historyEntry);
    
    if (userHistory.length > 50) {
        userHistory = userHistory.slice(0, 50);
    }
    
    saveUserData();
}

function loadFavoritesList() {
    const favoritesList = document.getElementById('favoritesList');
    if (!favoritesList) return;
    
    if (userFavorites.length === 0) {
        favoritesList.innerHTML = '<p class="empty-message">No favorites yet. Save some palettes!</p>';
        return;
    }
    
    favoritesList.innerHTML = userFavorites.map((fav, index) => `
        <div class="palette-card">
            <div class="palette-header">
                <h4>${fav.name}</h4>
                <span class="palette-date">${new Date(fav.timestamp).toLocaleDateString()}</span>
            </div>
            <div class="palette-colors">
                <div class="base-color" style="background-color: ${fav.base_color}"></div>
                ${fav.suggestions?.map(color => 
                    `<div class="suggestion-color" style="background-color: ${color}"></div>`
                ).join('')}
            </div>
            <div class="palette-info">
                <span class="info-chip">${fav.skin_tone}</span>
                <span class="info-chip">${fav.gender || 'Male'}</span>
            </div>
            <div class="palette-actions">
                <button class="btn-small load-palette" data-index="${index}" data-favorite="true">
                    <i class="fas fa-eye"></i> View
                </button>
                <button class="btn-small delete-favorite" data-index="${index}">
                    <i class="fas fa-trash"></i> Delete
                </button>
            </div>
        </div>
    `).join('');
    
    document.querySelectorAll('.load-palette').forEach(btn => {
        btn.addEventListener('click', function() {
            const index = parseInt(this.dataset.index);
            const isFavorite = this.dataset.favorite === 'true';
            loadPalette(index, isFavorite);
        });
    });
    
    document.querySelectorAll('.delete-favorite').forEach(btn => {
        btn.addEventListener('click', function() {
            const index = parseInt(this.dataset.index);
            deleteFavorite(index);
        });
    });
}

function loadHistoryList() {
    const historyList = document.getElementById('historyList');
    if (!historyList) return;
    
    if (userHistory.length === 0) {
        historyList.innerHTML = '<p class="empty-message">No history yet.</p>';
        return;
    }
    
    historyList.innerHTML = userHistory.map((item, index) => `
        <div class="palette-card">
            <div class="palette-header">
                <h4>Palette ${index + 1}</h4>
                <span class="palette-date">${new Date(item.timestamp).toLocaleDateString()}</span>
            </div>
            <div class="palette-colors">
                <div class="base-color" style="background-color: ${item.base_color}"></div>
                ${item.suggestions?.map(color => 
                    `<div class="suggestion-color" style="background-color: ${color}"></div>`
                ).join('')}
            </div>
            <div class="palette-info">
                <span class="info-chip">${item.skin_tone}</span>
                <span class="info-chip">${item.gender || 'Male'}</span>
            </div>
            <div class="palette-actions">
                <button class="btn-small load-palette" data-index="${index}" data-favorite="false">
                    <i class="fas fa-eye"></i> View
                </button>
            </div>
        </div>
    `).join('');
    
    document.querySelectorAll('.load-palette').forEach(btn => {
        btn.addEventListener('click', function() {
            const index = parseInt(this.dataset.index);
            const isFavorite = this.dataset.favorite === 'true';
            loadPalette(index, isFavorite);
        });
    });
}

function deleteFavorite(index) {
    if (confirm('Are you sure you want to delete this favorite?')) {
        userFavorites.splice(index, 1);
        saveUserData();
        loadFavoritesList();
        showNotification('Favorite deleted', 'success');
    }
}

function loadPalette(index, isFavorite) {
    const data = isFavorite ? userFavorites[index] : userHistory[index];
    
    if (!data) {
        showNotification('Palette data not found', 'error');
        return;
    }
    
    closeModal();
    
    currentGender = data.gender || 'Male';
    
    window.currentResultData = {
        selected_color: data.base_color,
        suggestions: data.suggestions,
        skin_tone_category: data.skin_tone,
        garment_type: data.garment_type,
        garment_name: data.garment_type.replace('_', ' ').toUpperCase(),
        suggestion_for: 'Matching Colors',
        gender: data.gender || 'Male'
    };
    
    displayPalette(data.suggestions, data.base_color, data.skin_tone);
    updateAvatar(data.base_color, data.suggestions, currentGender, data.garment_type);
    showCorrectAvatar(currentGender);
    
    goToResult();
    
    showNotification('Palette loaded!', 'success');
}

// ===== UTILITY FUNCTIONS =====
function copyToClipboard(text, element = null) {
    navigator.clipboard.writeText(text).then(() => {
        if (element) {
            const originalBg = element.style.backgroundColor;
            const originalContent = element.innerHTML;
            
            element.innerHTML = `
                <div style="display: flex; align-items: center; justify-content: center; height: 100%; color: white; font-weight: bold; font-size: 2rem; text-shadow: 0 2px 4px rgba(0,0,0,0.3);">
                    ✓
                </div>
            `;
            
            setTimeout(() => {
                element.innerHTML = originalContent;
                element.style.backgroundColor = originalBg;
            }, 1000);
        }
        showNotification(`Color ${text} copied to clipboard!`, 'success');
    }).catch(err => {
        console.error('Failed to copy:', err);
        showNotification('Failed to copy to clipboard', 'error');
    });
}

function showNotification(message, type = 'info') {
    const existingNotifications = document.querySelectorAll('.notification');
    existingNotifications.forEach(n => n.remove());
    
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    notification.textContent = message;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.classList.add('fade-out');
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}

function saveUserData() {
    localStorage.setItem('matchmuse_favorites', JSON.stringify(userFavorites));
    localStorage.setItem('matchmuse_history', JSON.stringify(userHistory));
}

function loadUserData() {
    try {
        const favorites = localStorage.getItem('matchmuse_favorites');
        const history = localStorage.getItem('matchmuse_history');
        
        if (favorites) userFavorites = JSON.parse(favorites);
        if (history) userHistory = JSON.parse(history);
    } catch (error) {
        console.error('Error loading user data:', error);
        userFavorites = [];
        userHistory = [];
    }
}

// Clean up on page unload
window.addEventListener('beforeunload', function() {
    stopCamera();
});

// Initialize app
console.log('MatchMuse Pro initialized successfully!');