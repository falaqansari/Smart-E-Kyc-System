let currentStep = 0;
let userName = '';
let sessionData = {
    skipped: {}
};
let warningCount = 0;
let faceDetectionInterval = null;
let modelsLoaded = false;

// Load face-api models
async function loadFaceModels() {
    try {
        await faceapi.nets.tinyFaceDetector.loadFromUri('https://cdn.jsdelivr.net/npm/@vladmandic/face-api/model');
        modelsLoaded = true;
        console.log('Face detection models loaded');
    } catch (err) {
        console.error('Failed to load face models:', err);
    }
}

// Start camera and face detection
window.addEventListener('load', async () => {
    await loadFaceModels();
    kycApp.startCamera();
    setTimeout(startFaceDetection, 2000);
});

// Face detection - only check for multiple faces
function startFaceDetection() {
    if (!modelsLoaded) return;
    
    faceDetectionInterval = setInterval(async () => {
        const video = document.getElementById('cameraFeed');
        if (!video || video.paused) return;
        
        try {
            const detections = await faceapi.detectAllFaces(video, new faceapi.TinyFaceDetectorOptions());
            const faceCount = detections.length;
            
            const warningBox = document.getElementById('warningBox');
            const warningMessage = document.getElementById('warningMessage');
            
            if (faceCount > 1) {
                warningCount++;
                document.getElementById('warningCount').textContent = warningCount;
                warningBox.style.display = 'block';
                warningBox.style.background = 'rgba(239, 68, 68, 0.1)';
                warningBox.style.borderColor = '#ef4444';
                warningMessage.textContent = 'Multiple faces detected! Remove extra person.';
                
                if (warningCount >= 3) {
                    clearInterval(faceDetectionInterval);
                    kycApp.showNotification('Application rejected: Multiple persons detected', 'error');
                    setTimeout(() => window.location.href = '/', 2000);
                }
                
                // Pause detection for 3 seconds after warning
                clearInterval(faceDetectionInterval);
                setTimeout(() => startFaceDetection(), 3000);
            } else {
                // 0 or 1 face - hide warning
                warningBox.style.display = 'none';
            }
        } catch (err) {
            console.error('Face detection error:', err);
        }
    }, 100);
}

// Skip step function
async function skipStep(stepName, nextStep) {
    sessionData.skipped[stepName] = true;
    
    // Mark as skipped in backend
    await kycApp.apiCall('/api/skip-step', 'POST', { step: stepName });
    
    kycApp.showNotification(`${stepName.toUpperCase()} step skipped (0 points)`, 'warning');
    
    // Move to next step
    if (nextStep === 6) {
        await generateFinalReport();
    }
    showStep(nextStep);
}

// Initialize dropdowns when KBA step is shown
function showStep(step) {
    document.querySelectorAll('.step-content').forEach(el => el.style.display = 'none');
    const element = document.getElementById(`step${step}`);
    if (element) {
        element.style.display = 'block';
    } else {
        console.error('Element not found:', `step${step}`);
    }
    currentStep = step;
    kycApp.updateProgress(step);
    const stepNumberEl = document.getElementById('stepNumber');
    if (stepNumberEl) stepNumberEl.textContent = step + 1;
    
    // Generate and display OTP when OTP step (step 3) is shown
    if (step === 3) {
        setTimeout(async () => {
            if (!sessionData.otp) {
                await generateOTP();
            } else {
                const otpDisplayEl = document.getElementById('otpDisplay');
                if (otpDisplayEl) {
                    otpDisplayEl.textContent = sessionData.otp;
                }
            }
        }, 100);
    }
    
    // Initialize date dropdowns when KBA step (step 5) is shown
    if (step === 5) {
        setTimeout(initializeDateDropdowns, 100);
    }
    
    // Hide left panel (camera) on result page (step 6)
    const leftPanel = document.querySelector('.left-panel');
    if (leftPanel) {
        leftPanel.style.display = step === 6 ? 'none' : 'block';
    }
}

async function submitName() {
    userName = document.getElementById('userName').value.trim();
    if (!userName) {
        kycApp.showNotification('Please enter your name', 'error');
        return;
    }
    
    kycApp.showLoading('Saving details...');
    const result = await kycApp.apiCall('/api/submit-name', 'POST', { name: userName });
    kycApp.hideLoading();
    
    if (result.success) {
        document.querySelectorAll('[id^="applicantName"]').forEach(el => el.textContent = userName);
        showStep(1);
    }
}

async function uploadAadhaar() {
    const front = document.getElementById('aadhaarFront').files[0];
    const back = document.getElementById('aadhaarBack').files[0];
    
    if (!front || !back) {
        kycApp.showNotification('Please upload both Aadhaar images', 'error');
        return;
    }
    
    if (front.size > 10*1024*1024 || back.size > 10*1024*1024) {
        kycApp.showNotification('File size exceeds 10 MB', 'error');
        return;
    }
    
    kycApp.showLoading('Extracting Aadhaar details...');
    
    const formData = new FormData();
    formData.append('front', front);
    formData.append('back', back);
    
    const result = await kycApp.uploadFile('/api/upload-aadhar', formData);
    kycApp.hideLoading();
    
    if (result.success) {
        kycApp.showNotification('Aadhaar uploaded successfully', 'success');
        updateScore(20);
        showStep(2);
    } else if (result.final_failure) {
        showValidationFailure('Aadhaar', result.errors, result.message);
    } else if (result.retry) {
        showValidationError('Aadhaar', result.errors, result.message, true);
    } else {
        kycApp.showNotification('Aadhaar upload failed', 'error');
    }
}

async function uploadPAN() {
    const pan = document.getElementById('panCard').files[0];
    
    if (!pan) {
        kycApp.showNotification('Please upload PAN card', 'error');
        return;
    }
    
    if (pan.size > 10*1024*1024) {
        kycApp.showNotification('File size exceeds 10 MB', 'error');
        return;
    }
    
    kycApp.showLoading('Extracting PAN details & validating...');
    
    const formData = new FormData();
    formData.append('pan', pan);
    
    const result = await kycApp.uploadFile('/api/upload-pan', formData);
    kycApp.hideLoading();
    
    if (result.success) {
        kycApp.showNotification('PAN validated successfully', 'success');
        updateScore(40);
        await generateOTP();
        showStep(3);
    } else if (result.final_failure) {
        showValidationFailure('PAN', result.errors, result.message);
    } else if (result.retry) {
        showValidationError('PAN', result.errors, result.message, true);
    } else {
        kycApp.showNotification('Validation failed: ' + (result.errors || []).join(', '), 'error');
    }
}

async function generateOTP() {
    const result = await kycApp.apiCall('/api/verify-otp', 'POST', {});
    if (result.otp) {
        const otpDisplayEl = document.getElementById('otpDisplay');
        if (otpDisplayEl) {
            otpDisplayEl.textContent = result.otp;
        }
        sessionData.otp = result.otp;
    }
}

async function verifyOTP() {
    const otp = document.getElementById('otpInput').value.trim();
    
    if (!otp || otp.length !== 6) {
        kycApp.showNotification('Please enter 6-digit OTP', 'error');
        return;
    }
    
    kycApp.showLoading('Verifying OTP...');
    const result = await kycApp.apiCall('/api/verify-otp', 'POST', { otp });
    kycApp.hideLoading();
    
    if (result.success) {
        kycApp.showNotification('OTP verified successfully', 'success');
        updateScore(60); // +20 for OTP
        showStep(4);
    } else {
        kycApp.showNotification('Invalid OTP', 'error');
    }
}

let modalStream = null;

async function openCaptureModal() {
    const modal = document.getElementById('captureModal');
    const modalCamera = document.getElementById('modalCamera');
    const capturedImage = document.getElementById('capturedImage');
    const captureBtn = document.getElementById('captureBtn');
    const recaptureBtn = document.getElementById('recaptureBtn');
    const confirmBtn = document.getElementById('confirmBtn');
    
    // Reset modal state
    capturedImage.style.display = 'none';
    modalCamera.style.display = 'block';
    captureBtn.style.display = 'inline-block';
    recaptureBtn.style.display = 'none';
    confirmBtn.style.display = 'none';
    
    // Start camera in modal
    try {
        modalStream = await navigator.mediaDevices.getUserMedia({ 
            video: { width: 640, height: 480, facingMode: 'user' } 
        });
        modalCamera.srcObject = modalStream;
        modal.style.display = 'flex';
    } catch (err) {
        kycApp.showNotification('Camera access denied', 'error');
    }
}

function closeCaptureModal() {
    const modal = document.getElementById('captureModal');
    if (modalStream) {
        modalStream.getTracks().forEach(track => track.stop());
        modalStream = null;
    }
    modal.style.display = 'none';
}

async function captureSelfie() {
    const modalCamera = document.getElementById('modalCamera');
    const canvas = document.getElementById('captureCanvas');
    const capturedImage = document.getElementById('capturedImage');
    const captureBtn = document.getElementById('captureBtn');
    const recaptureBtn = document.getElementById('recaptureBtn');
    const confirmBtn = document.getElementById('confirmBtn');
    
    // Set canvas size
    canvas.width = modalCamera.videoWidth;
    canvas.height = modalCamera.videoHeight;
    
    // Capture frame
    const ctx = canvas.getContext('2d');
    ctx.drawImage(modalCamera, 0, 0);
    
    // Convert to blob
    canvas.toBlob((blob) => {
        sessionData.selfieBlob = blob;
        
        // Show captured image
        const url = URL.createObjectURL(blob);
        capturedImage.src = url;
        capturedImage.style.display = 'block';
        modalCamera.style.display = 'none';
        
        // Update buttons
        captureBtn.style.display = 'none';
        recaptureBtn.style.display = 'inline-block';
        confirmBtn.style.display = 'inline-block';
        
        kycApp.showNotification('Photo captured!', 'success');
    }, 'image/jpeg', 0.95);
}

function recaptureSelfie() {
    const modalCamera = document.getElementById('modalCamera');
    const capturedImage = document.getElementById('capturedImage');
    const captureBtn = document.getElementById('captureBtn');
    const recaptureBtn = document.getElementById('recaptureBtn');
    const confirmBtn = document.getElementById('confirmBtn');
    
    // Show camera again
    capturedImage.style.display = 'none';
    modalCamera.style.display = 'block';
    captureBtn.style.display = 'inline-block';
    recaptureBtn.style.display = 'none';
    confirmBtn.style.display = 'none';
}

async function confirmCapture() {
    closeCaptureModal();
    await verifyFace();
}

async function verifyFace() {
    if (!sessionData.selfieBlob) {
        kycApp.showNotification('Please capture a selfie first', 'error');
        return;
    }
    
    kycApp.showLoading('Verifying face (may take 30-60 seconds)...');
    
    const formData = new FormData();
    formData.append('selfie', sessionData.selfieBlob, 'selfie.jpg');
    
    try {
        const response = await fetch('/api/verify-face', {
            method: 'POST',
            body: formData
        });
        
        const result = await response.json();
        kycApp.hideLoading();
        
        console.log('Face verification result:', result);
        
        if (result.match) {
            kycApp.showNotification('Face verified successfully', 'success');
            const faceScore = calculateFaceScore(result.distance);
            updateScore(60 + faceScore); // Add face score
            sessionData.faceResult = result;
            showStep(5);
        } else if (result.retry && result.attempts < result.max_attempts) {
            kycApp.showNotification(result.message, 'warning');
            // Allow retry - stay on same step
        } else if (result.final_failure) {
            // Show failure options instead of continuing to KBA
            showFaceFailureOptions();
        } else {
            kycApp.showNotification(result.message || 'Face verification failed', 'error');
            // Continue to KBA for other failures
            sessionData.faceResult = result;
            showStep(5);
        }
    } catch (err) {
        kycApp.hideLoading();
        console.error('Face verification error:', err);
        kycApp.showNotification('Error during face verification. Check console for details.', 'error');
    }
}

function calculateFaceScore(distance) {
    if (distance <= 0.3) return 25;
    if (distance <= 0.4) return 23;
    if (distance <= 0.5) return 20;
    if (distance <= 0.6) return 15;
    if (distance <= 0.7) return 10;
    return 5;
}

// Show failure options after 3 failed face attempts
function showFaceFailureOptions() {
    const mainContent = document.getElementById('mainContent');
    mainContent.innerHTML = `
        <div class="step-content">
            <h2>❌ Face Verification Failed</h2>
            <div class="result-card rejected">
                <h3>Face verification failed after 3 attempts</h3>
                <p>Your face could not be matched with the Aadhaar photo.</p>
            </div>
            
            <div class="info-box" style="margin: 30px 0;">
                <strong>📋 What would you like to do?</strong>
                <p>Choose one of the options below to proceed:</p>
            </div>
            
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-top: 30px;">
                <button class="btn" onclick="restartApplication()" style="background: #10b981;">
                    🔄 Restart Application
                    <p style="font-size: 12px; margin-top: 5px; opacity: 0.8;">Start over with new documents</p>
                </button>
                <button class="btn" onclick="requestManualKYC()" style="background: #f59e0b;">
                    👤 Request Manual KYC
                    <p style="font-size: 12px; margin-top: 5px; opacity: 0.8;">Human verification process</p>
                </button>
            </div>
            
            <div style="text-align: center; margin-top: 30px;">
                <button class="btn btn-danger" onclick="window.location.href='/'">
                    🏠 Back to Home
                </button>
            </div>
        </div>
    `;
}

// Restart application
function restartApplication() {
    if (confirm('Are you sure you want to restart the application? All progress will be lost.')) {
        // Clear session data
        sessionData = {};
        currentStep = 0;
        warningCount = 0;
        
        // Reset form
        document.querySelectorAll('input').forEach(input => {
            input.value = '';
            input.files = null;
        });
        
        // Reset score
        updateScore(0);
        
        // Go back to step 0
        location.reload();
    }
}

// Request manual KYC
async function requestManualKYC() {
    // Generate report with manual review status
    const result = await kycApp.apiCall('/api/generate-report', 'POST', {});
    
    const mainContent = document.getElementById('mainContent');
    mainContent.innerHTML = `
        <div class="step-content">
            <h2>👤 Manual KYC Request</h2>
            <div class="result-card review">
                <h3>✅ Manual KYC Request Submitted</h3>
                <p>Your request for manual verification has been submitted.</p>
            </div>
            
            <div class="info-box" style="margin: 30px 0;">
                <strong>📋 What happens next?</strong>
                <ul>
                    <li>Our verification team will review your documents manually</li>
                    <li>You will receive an email/SMS with the verification result</li>
                    <li>Processing time: 2-3 business days</li>
                    <li>Reference ID: ${result.ticket_id}</li>
                </ul>
            </div>
            
            <div style="text-align: center; margin-top: 30px;">
                <button class="btn" onclick="window.location.href='/'">
                    🏠 Back to Home
                </button>
            </div>
        </div>
    `;
    
    kycApp.showNotification('Manual KYC request submitted successfully', 'success');
}
function toggleDateInput() {
    const dateInput = document.getElementById('kbaQ1');
    const textInput = document.getElementById('kbaQ1Text');
    
    if (dateInput.style.display === 'none') {
        dateInput.style.display = 'block';
        textInput.style.display = 'none';
    } else {
        dateInput.style.display = 'none';
        textInput.style.display = 'block';
    }
}

function formatDateInput() {
    const dateInput = document.getElementById('kbaQ1');
    const textInput = document.getElementById('kbaQ1Text');
    
    if (dateInput.value) {
        const date = new Date(dateInput.value);
        const day = String(date.getDate()).padStart(2, '0');
        const month = String(date.getMonth() + 1).padStart(2, '0');
        const year = date.getFullYear();
        const formattedDate = `${day}/${month}/${year}`;
        
        textInput.value = formattedDate;
        dateInput.value = formattedDate;
    }
}

async function verifyKBA() {
    let q1 = document.getElementById('kbaQ1').value.trim();
    const q2 = document.getElementById('kbaQ2').value.trim();
    const q3 = document.getElementById('kbaQ3').value.trim();
    
    // If date picker is used, format the date
    if (document.getElementById('kbaQ1').type === 'date' && q1) {
        const date = new Date(q1);
        const day = String(date.getDate()).padStart(2, '0');
        const month = String(date.getMonth() + 1).padStart(2, '0');
        const year = date.getFullYear();
        q1 = `${day}/${month}/${year}`;
    }
    
    if (!q1 || !q2 || !q3) {
        kycApp.showNotification('Please answer all questions', 'error');
        return;
    }
    
    console.log('KBA Answers:', { dob: q1, aadhar_middle_4: q2, pan_digits: q3 });
    
    kycApp.showLoading('Verifying answers...');
    const result = await kycApp.apiCall('/api/verify-kba', 'POST', {
        dob: q1,
        aadhar_middle_4: q2,
        pan_digits: q3
    });
    kycApp.hideLoading();
    
    console.log('KBA Result:', result);
    
    if (result.passed) {
        kycApp.showNotification('KBA passed successfully', 'success');
        const currentScore = 60 + (sessionData.faceResult ? calculateFaceScore(sessionData.faceResult.distance) : 0);
        updateScore(currentScore + 20); // +20 for KBA
        await generateFinalReport();
        showStep(6);
    } else {
        kycApp.showNotification(`KBA Failed: ${result.correct}/3 correct (Need 2/3)`, 'error');
    }
}

async function generateFinalReport() {
    kycApp.showLoading('Generating your KYC report...');
    
    try {
        const result = await kycApp.apiCall('/api/generate-report', 'POST', {});
        kycApp.hideLoading();
        
        if (result && result.ticket_id) {
            sessionData.report = result;
            displayReport(result);
        } else {
            console.error('Invalid report response:', result);
            kycApp.showNotification('Failed to generate report', 'error');
        }
    } catch (err) {
        kycApp.hideLoading();
        console.error('Report generation error:', err);
        kycApp.showNotification('Error generating report', 'error');
    }
}

function displayReport(report) {
    const mainContent = document.getElementById('mainContent');
    const leftPanel = document.querySelector('.left-panel');
    
    // Hide left panel for full-page report
    if (leftPanel) leftPanel.style.display = 'none';
    
    // Determine status colors and icons
    let statusColor, statusBg, statusIcon, statusTitle, statusMessage;
    
    if (report.decision.decision === 'APPROVED') {
        statusColor = '#10b981';
        statusBg = 'linear-gradient(135deg, #10b981, #059669)';
        statusIcon = '✅';
        statusTitle = 'APPLICATION APPROVED';
        statusMessage = 'Congratulations! Your KYC verification is complete.';
    } else if (report.decision.decision === 'REJECTED') {
        statusColor = '#ef4444';
        statusBg = 'linear-gradient(135deg, #ef4444, #dc2626)';
        statusIcon = '❌';
        statusTitle = 'APPLICATION REJECTED';
        statusMessage = 'Your application could not be approved at this time.';
    } else {
        statusColor = '#f59e0b';
        statusBg = 'linear-gradient(135deg, #f59e0b, #d97706)';
        statusIcon = '⚠️';
        statusTitle = 'MANUAL REVIEW REQUIRED';
        statusMessage = 'Your application requires manual verification.';
    }
    
    const faceDistance = sessionData.faceResult?.distance || 1.0;
    const facePercentage = Math.max(0, (1 - faceDistance) * 100).toFixed(1);
    const breakdown = report.risk_result.breakdown;
    
    // Full-page attractive report
    mainContent.innerHTML = `
        <div style="min-height: 100vh; display: flex; flex-direction: column; gap: 30px; padding: 20px;">
            
            <!-- Hero Status Card -->
            <div style="background: ${statusBg}; border-radius: 20px; padding: 60px 40px; text-align: center; color: white; box-shadow: 0 20px 60px rgba(0,0,0,0.3); position: relative; overflow: hidden;">
                <div style="position: absolute; top: -50px; right: -50px; width: 200px; height: 200px; background: rgba(255,255,255,0.1); border-radius: 50%; filter: blur(40px);"></div>
                <div style="position: absolute; bottom: -30px; left: -30px; width: 150px; height: 150px; background: rgba(255,255,255,0.1); border-radius: 50%; filter: blur(30px);"></div>
                
                <div style="position: relative; z-index: 1;">
                    <div style="font-size: 100px; margin-bottom: 20px; animation: bounce 1s ease-in-out;">${statusIcon}</div>
                    <h1 style="margin: 0; font-size: 42px; font-weight: 800; letter-spacing: 2px; text-shadow: 0 4px 20px rgba(0,0,0,0.3);">${statusTitle}</h1>
                    <p style="margin: 20px 0 0 0; font-size: 18px; opacity: 0.95;">${statusMessage}</p>
                </div>
            </div>
            
            <!-- Key Metrics Grid -->
            <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px;">
                <div style="background: linear-gradient(135deg, rgba(99, 102, 241, 0.1), rgba(139, 92, 246, 0.1)); border-radius: 15px; padding: 30px; text-align: center; border: 2px solid rgba(99, 102, 241, 0.3); transition: transform 0.3s;" onmouseover="this.style.transform='translateY(-5px)'" onmouseout="this.style.transform='translateY(0)'>">
                    <div style="font-size: 40px; margin-bottom: 15px;">🎫</div>
                    <p style="margin: 0; font-size: 12px; opacity: 0.7; text-transform: uppercase; letter-spacing: 1.5px; font-weight: 600;">Ticket ID</p>
                    <h2 style="margin: 10px 0 0 0; font-size: 28px; color: #6366f1; font-weight: 700;">${report.ticket_id}</h2>
                </div>
                
                <div style="background: linear-gradient(135deg, rgba(16, 185, 129, 0.1), rgba(5, 150, 105, 0.1)); border-radius: 15px; padding: 30px; text-align: center; border: 2px solid rgba(16, 185, 129, 0.3); transition: transform 0.3s;" onmouseover="this.style.transform='translateY(-5px)'" onmouseout="this.style.transform='translateY(0)'>">
                    <div style="font-size: 40px; margin-bottom: 15px;">📊</div>
                    <p style="margin: 0; font-size: 12px; opacity: 0.7; text-transform: uppercase; letter-spacing: 1.5px; font-weight: 600;">Final Score</p>
                    <h2 style="margin: 10px 0 0 0; font-size: 28px; color: #10b981; font-weight: 700;">${report.risk_result.total_score}/100</h2>
                </div>
                
                <div style="background: linear-gradient(135deg, rgba(245, 158, 11, 0.1), rgba(217, 119, 6, 0.1)); border-radius: 15px; padding: 30px; text-align: center; border: 2px solid rgba(245, 158, 11, 0.3); transition: transform 0.3s;" onmouseover="this.style.transform='translateY(-5px)'" onmouseout="this.style.transform='translateY(0)'>">
                    <div style="font-size: 40px; margin-bottom: 15px;">👤</div>
                    <p style="margin: 0; font-size: 12px; opacity: 0.7; text-transform: uppercase; letter-spacing: 1.5px; font-weight: 600;">Face Match</p>
                    <h2 style="margin: 10px 0 0 0; font-size: 28px; color: #f59e0b; font-weight: 700;">${facePercentage}%</h2>
                </div>
            </div>
            
            <!-- Score Breakdown -->
            <div style="background: var(--card-bg); border-radius: 20px; padding: 35px; border: 1px solid var(--border-color); box-shadow: 0 10px 30px rgba(0,0,0,0.1);">
                <h2 style="margin: 0 0 30px 0; font-size: 24px; display: flex; align-items: center; gap: 12px;">
                    <span style="font-size: 32px;">📈</span> Verification Breakdown
                </h2>
                <div style="display: grid; gap: 18px;">
                    ${[
                        { label: 'OTP Verified', score: breakdown.otp_verified, max: 20, icon: '📱', color: '#10b981' },
                        { label: 'PAN Valid', score: breakdown.pan_valid, max: 20, icon: '💳', color: '#3b82f6' },
                        { label: 'Name Match', score: breakdown.name_match, max: 20, icon: '✅', color: '#8b5cf6' },
                        { label: 'Face Match', score: breakdown.face_match, max: 25, icon: '👤', color: '#f59e0b' },
                        { label: 'KBA Correct', score: breakdown.kba_correct, max: 15, icon: '❓', color: '#ec4899' }
                    ].map(item => {
                        const percentage = (item.score / item.max) * 100;
                        return `
                            <div style="background: linear-gradient(135deg, rgba(99, 102, 241, 0.05), rgba(139, 92, 246, 0.05)); padding: 20px; border-radius: 12px; border-left: 5px solid ${item.color};">
                                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
                                    <span style="font-weight: 600; font-size: 16px;">${item.icon} ${item.label}</span>
                                    <span style="font-weight: 700; font-size: 18px; color: ${item.color};">${item.score}/${item.max}</span>
                                </div>
                                <div style="background: rgba(0,0,0,0.1); height: 10px; border-radius: 5px; overflow: hidden;">
                                    <div style="background: ${item.color}; height: 100%; width: ${percentage}%; transition: width 1s ease; border-radius: 5px;"></div>
                                </div>
                            </div>
                        `;
                    }).join('')}
                </div>
            </div>
            
            <!-- Decision Reasons -->
            <div style="background: var(--card-bg); border-radius: 20px; padding: 35px; border: 1px solid var(--border-color); box-shadow: 0 10px 30px rgba(0,0,0,0.1);">
                <h2 style="margin: 0 0 25px 0; font-size: 24px; display: flex; align-items: center; gap: 12px;">
                    <span style="font-size: 32px;">📝</span> Decision Summary
                </h2>
                <div style="display: grid; gap: 12px;">
                    ${report.decision.reasons.map(reason => `
                        <div style="padding: 16px 20px; background: linear-gradient(135deg, rgba(99, 102, 241, 0.05), rgba(139, 92, 246, 0.05)); border-radius: 10px; display: flex; align-items: center; gap: 15px; border-left: 4px solid ${statusColor};">
                            <span style="font-size: 24px;">📌</span>
                            <span style="font-size: 15px;">${reason}</span>
                        </div>
                    `).join('')}
                </div>
            </div>
            
            <!-- Action Buttons -->
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-top: 10px;">
                <button onclick="downloadReport()" style="background: linear-gradient(135deg, #6366f1, #8b5cf6); color: white; border: none; padding: 20px; border-radius: 12px; font-size: 18px; font-weight: 600; cursor: pointer; transition: transform 0.2s, box-shadow 0.2s; box-shadow: 0 10px 30px rgba(99, 102, 241, 0.3);" onmouseover="this.style.transform='translateY(-3px)'; this.style.boxShadow='0 15px 40px rgba(99, 102, 241, 0.4)'" onmouseout="this.style.transform='translateY(0)'; this.style.boxShadow='0 10px 30px rgba(99, 102, 241, 0.3)'">
                    📥 Download Report
                </button>
                <button onclick="window.location.href='/'" style="background: linear-gradient(135deg, #10b981, #059669); color: white; border: none; padding: 20px; border-radius: 12px; font-size: 18px; font-weight: 600; cursor: pointer; transition: transform 0.2s, box-shadow 0.2s; box-shadow: 0 10px 30px rgba(16, 185, 129, 0.3);" onmouseover="this.style.transform='translateY(-3px)'; this.style.boxShadow='0 15px 40px rgba(16, 185, 129, 0.4)'" onmouseout="this.style.transform='translateY(0)'; this.style.boxShadow='0 10px 30px rgba(16, 185, 129, 0.3)'">
                    🏠 Back to Home
                </button>
            </div>
            
        </div>
        
        <style>
            @keyframes bounce {
                0%, 100% { transform: translateY(0); }
                50% { transform: translateY(-20px); }
            }
        </style>
    `;
    
    // Update header score
    updateScore(report.risk_result.total_score);
}

function updateScore(score) {
    document.getElementById('currentScore').textContent = score + '/100';
}

// Initialize date dropdowns
function initializeDateDropdowns() {
    const daySelect = document.getElementById('dobDay');
    const monthSelect = document.getElementById('dobMonth');
    const yearSelect = document.getElementById('dobYear');
    
    if (!daySelect || !monthSelect || !yearSelect) return;
    
    // Populate days (1-31)
    for (let i = 1; i <= 31; i++) {
        const option = document.createElement('option');
        option.value = String(i).padStart(2, '0');
        option.textContent = i;
        daySelect.appendChild(option);
    }
    
    // Populate months
    const months = ['January', 'February', 'March', 'April', 'May', 'June',
                   'July', 'August', 'September', 'October', 'November', 'December'];
    months.forEach((month, index) => {
        const option = document.createElement('option');
        option.value = String(index + 1).padStart(2, '0');
        option.textContent = month;
        monthSelect.appendChild(option);
    });
    
    // Populate years (1950-2010)
    for (let i = 2010; i >= 1950; i--) {
        const option = document.createElement('option');
        option.value = i;
        option.textContent = i;
        yearSelect.appendChild(option);
    }
    
    // Add change listeners that preserve selections
    daySelect.addEventListener('change', updateDateInput);
    monthSelect.addEventListener('change', updateDateInput);
    yearSelect.addEventListener('change', updateDateInput);
}

// Update date input when dropdowns change
function updateDateInput() {
    const day = document.getElementById('dobDay').value;
    const month = document.getElementById('dobMonth').value;
    const year = document.getElementById('dobYear').value;
    const dateInput = document.getElementById('kbaQ1');
    
    if (day && month && year) {
        dateInput.value = `${day}/${month}/${year}`;
    }
}

// Show validation error with retry option
function showValidationError(docType, errors, message, canRetry) {
    const mainContent = document.getElementById('mainContent');
    const errorList = errors.map(e => `<li>${e}</li>`).join('');
    
    mainContent.innerHTML = `
        <div class="step-content">
            <h2>❌ ${docType} Validation Failed</h2>
            <div class="result-card rejected" style="background: rgba(239, 68, 68, 0.1); border: 2px solid #ef4444;">
                <h3 style="color: #ef4444;">Document validation failed</h3>
                <p>${message}</p>
            </div>
            
            <div class="info-box" style="margin: 30px 0; background: rgba(239, 68, 68, 0.05);">
                <strong>🚫 Validation Errors:</strong>
                <ul style="margin-top: 10px;">
                    ${errorList}
                </ul>
            </div>
            
            <div style="text-align: center; margin-top: 30px;">
                <button class="btn" onclick="location.reload()" style="background: #f59e0b;">
                    🔄 Retry Upload
                </button>
            </div>
        </div>
    `;
}

// Show final validation failure with home option
function showValidationFailure(docType, errors, message) {
    const mainContent = document.getElementById('mainContent');
    const errorList = errors.map(e => `<li>${e}</li>`).join('');
    
    mainContent.innerHTML = `
        <div class="step-content">
            <h2>❌ ${docType} Validation Failed</h2>
            <div class="result-card rejected" style="background: rgba(239, 68, 68, 0.1); border: 2px solid #ef4444;">
                <h3 style="color: #ef4444;">Validation failed after 2 attempts</h3>
                <p>${message}</p>
            </div>
            
            <div class="info-box" style="margin: 30px 0; background: rgba(239, 68, 68, 0.05);">
                <strong>🚫 Validation Errors:</strong>
                <ul style="margin-top: 10px;">
                    ${errorList}
                </ul>
            </div>
            
            <div class="info-box" style="margin: 30px 0;">
                <strong>📋 What to do next?</strong>
                <ul style="margin-top: 10px;">
                    <li>Verify your documents are correct and clear</li>
                    <li>Ensure all text is readable</li>
                    <li>Check that document numbers match</li>
                    <li>Start a new application with correct documents</li>
                </ul>
            </div>
            
            <div style="text-align: center; margin-top: 30px;">
                <button class="btn" onclick="window.location.href='/'" style="background: #6366f1;">
                    🏠 Back to Home
                </button>
            </div>
        </div>
    `;
}

function downloadReport() {
    const report = sessionData.report;
    const content = `
========================================
       KYC APPLICATION REPORT
========================================

Ticket ID: ${report.ticket_id}
Generated: ${new Date().toLocaleString()}

--- APPLICANT DETAILS ---
Name: ${userName}

--- VERIFICATION RESULTS ---
Decision: ${report.decision.decision}
Risk Score: ${report.risk_result.total_score}/100

--- SCORE BREAKDOWN ---
OTP Verified: ${report.risk_result.breakdown.otp_verified}/20
PAN Valid: ${report.risk_result.breakdown.pan_valid}/20
Name Match: ${report.risk_result.breakdown.name_match}/20
Face Match: ${report.risk_result.breakdown.face_match}/25
KBA Correct: ${report.risk_result.breakdown.kba_correct}/15

--- DECISION REASONS ---
${report.decision.reasons.map(r => '• ' + r).join('\n')}

========================================
        Smart e-KYC System
========================================
    `;
    
    const blob = new Blob([content], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `KYC_Report_${report.ticket_id}.txt`;
    a.click();
}
