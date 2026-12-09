
/* =========================================
   PROFILEGUARD AI - MAIN JAVASCRIPT
   Email OTP Authentication + Hybrid ML + Gemini AI
   + Prediction History
========================================= */


/* =========================================
   1. COMMON ELEMENTS
========================================= */

const profileForm = document.getElementById("profileForm");
const resultDiv = document.getElementById("result");
const resultPlaceholder = document.getElementById("resultPlaceholder");

const geminiAnalysisContainer = document.getElementById("geminiAnalysisContainer");
const geminiAnalysis = document.getElementById("geminiAnalysis");

const authContainer = document.getElementById("authContainer");
const appLayout = document.getElementById("appLayout");

const loginForm = document.getElementById("loginForm");
const registerForm = document.getElementById("registerForm");
const otpForm = document.getElementById("otpForm");

const loginMessage = document.getElementById("loginMessage");
const registerMessage = document.getElementById("registerMessage");
const otpMessage = document.getElementById("otpMessage");

const analyzeButton = profileForm.querySelector(".analyze-button");

// Prediction History elements
const historyList = document.getElementById("historyList");
const historyMessage = document.getElementById("historyMessage");
const refreshHistoryButton = document.getElementById("refreshHistoryButton");


/* =========================================
   2. COMMON API HELPERS
========================================= */

async function getResponseData(response) {

    let data = {};

    try {
        data = await response.json();
    } catch {
        data = {};
    }

    if (!response.ok) {
        throw new Error(
            data.detail || data.message || "Something went wrong."
        );
    }

    return data;
}


async function sendFormData(url, values) {

    const formData = new URLSearchParams();

    Object.entries(values).forEach(([key, value]) => {
        formData.append(key, value);
    });

    const response = await fetch(url, {
        method: "POST",
        headers: {
            "Content-Type": "application/x-www-form-urlencoded"
        },
        body: formData,
        credentials: "same-origin"
    });

    return getResponseData(response);
}


/* =========================================
   3. SAFE TEXT DISPLAY
========================================= */

function escapeHTML(value) {

    return String(value ?? "").replace(/[&<>"']/g, character => {

        const entities = {
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#039;"
        };

        return entities[character];

    });

}


/* =========================================
   4. GEMINI AI REPORT CONTROL
========================================= */

function hideGeminiAnalysis() {

    geminiAnalysisContainer.hidden = true;
    geminiAnalysisContainer.style.display = "none";

    geminiAnalysis.textContent = "";

}


function showGeminiAnalysis(result) {

    const aiReport = result.ai_analysis;

    if (
        result.ai_analysis_available !== true ||
        typeof aiReport !== "string" ||
        !aiReport.trim()
    ) {
        hideGeminiAnalysis();
        return;
    }

    function escapeMarkdownHTML(text) {
        return text
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;")
            .replace(/"/g, "&quot;")
            .replace(/'/g, "&#039;");
    }

    const cleanedReport = aiReport.replace(/\\([#*])/g, "$1");

    function formatInline(text) {

        let safeText = escapeMarkdownHTML(text);

        safeText = safeText.replace(
            /\*\*(.+?)\*\*/g,
            "<strong>$1</strong>"
        );

        safeText = safeText.replace(
            /\*(.+?)\*/g,
            "<em>$1</em>"
        );

        return safeText;
    }

    const lines = cleanedReport.split(/\r?\n/);
    let html = "";
    let inList = false;

    lines.forEach(line => {

        const trimmedLine = line.trim();

        if (!trimmedLine) {
            if (inList) {
                html += "</ul>";
                inList = false;
            }
            return;
        }

        if (trimmedLine.startsWith("### ")) {

            if (inList) {
                html += "</ul>";
                inList = false;
            }

            html += `<h4>${formatInline(trimmedLine.substring(4))}</h4>`;
        }

        else if (trimmedLine.startsWith("## ")) {

            if (inList) {
                html += "</ul>";
                inList = false;
            }

            html += `<h3>${formatInline(trimmedLine.substring(3))}</h3>`;
        }

        else if (trimmedLine.startsWith("# ")) {

            if (inList) {
                html += "</ul>";
                inList = false;
            }

            html += `<h2>${formatInline(trimmedLine.substring(2))}</h2>`;
        }

        else if (/^[-*]\s+/.test(trimmedLine)) {

            if (!inList) {
                html += "<ul>";
                inList = true;
            }

            html += `<li>${formatInline(trimmedLine.replace(/^[-*]\s+/, ""))}</li>`;
        }

        else {

            if (inList) {
                html += "</ul>";
                inList = false;
            }

            html += `<p>${formatInline(trimmedLine)}</p>`;
        }
    });

    if (inList) {
        html += "</ul>";
    }

    geminiAnalysis.innerHTML = html;

    geminiAnalysisContainer.hidden = false;
    geminiAnalysisContainer.style.display = "block";
    geminiAnalysisContainer.style.marginTop = "20px";
    geminiAnalysisContainer.style.padding = "16px";
    geminiAnalysisContainer.style.borderRadius = "12px";
    geminiAnalysisContainer.style.backgroundColor = "rgba(139, 92, 246, 0.08)";
    geminiAnalysisContainer.style.border = "1px solid rgba(139, 92, 246, 0.25)";

    geminiAnalysis.style.color = "#dbe7f5";
    geminiAnalysis.style.fontSize = "13px";
    geminiAnalysis.style.lineHeight = "1.8";
    geminiAnalysis.style.overflowWrap = "anywhere";
    geminiAnalysis.style.marginTop = "14px";

    geminiAnalysis.querySelectorAll("h2, h3, h4").forEach(heading => {
        heading.style.color = "#a78bfa";
        heading.style.marginTop = "16px";
        heading.style.marginBottom = "8px";
    });

    geminiAnalysis.querySelectorAll("ul").forEach(list => {
        list.style.paddingLeft = "22px";
        list.style.marginTop = "8px";
        list.style.marginBottom = "12px";
    });

    geminiAnalysis.querySelectorAll("p").forEach(paragraph => {
        paragraph.style.marginBottom = "10px";
    });

}


/* =========================================
   5. AUTHENTICATION MESSAGE
========================================= */

function showAuthMessage(element, message, type = "error") {

    element.textContent = message;
    element.className = "auth-message " + type;

}


function clearAuthMessages() {

    [loginMessage, registerMessage, otpMessage].forEach(element => {

        element.textContent = "";
        element.className = "auth-message";

    });

}


/* =========================================
   6. AUTHENTICATION PAGE CONTROL
========================================= */

function showAuthentication() {

    authContainer.style.display = "flex";
    appLayout.style.display = "none";

}


function showDashboard() {

    authContainer.style.display = "none";
    appLayout.style.display = "flex";

    loadPredictionHistory();

}


function showLoginForm() {

    loginForm.hidden = false;
    registerForm.hidden = true;
    otpForm.hidden = true;

    clearAuthMessages();

}


function showRegisterForm() {

    loginForm.hidden = true;
    registerForm.hidden = false;
    otpForm.hidden = true;

    clearAuthMessages();

}


function showOTPForm(userId) {

    loginForm.hidden = true;
    registerForm.hidden = true;
    otpForm.hidden = false;

    document.getElementById("otpUserId").value = userId;

    clearAuthMessages();

}


/* =========================================
   7. CHECK EXISTING LOGIN SESSION
========================================= */

async function checkLoginSession() {

    showAuthentication();

    try {

        const response = await fetch("/me", {
            method: "GET",
            credentials: "same-origin"
        });

        if (!response.ok) {
            showLoginForm();
            return;
        }

        await response.json();

        showDashboard();

    } catch (error) {

        showLoginForm();

        showAuthMessage(
            loginMessage,
            "Unable to connect to the server. Please try again."
        );

    }

}


/* =========================================
   8. LOGIN - EMAIL ONLY
========================================= */

loginForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    const email = document.getElementById("loginIdentifier").value.trim();
    const password = document.getElementById("loginPassword").value;

    const button = loginForm.querySelector(".auth-button");

    if (!email || !password) {

        showAuthMessage(
            loginMessage,
            "Please enter your email and password."
        );

        return;
    }

    button.disabled = true;
    button.textContent = "Signing in...";

    try {

        await sendFormData("/login", {
            identifier: email,
            password: password
        });

        loginForm.reset();

        showDashboard();

    } catch (error) {

        showAuthMessage(
            loginMessage,
            error.message
        );

    } finally {

        button.disabled = false;
        button.innerHTML = `
            <i class="fa-solid fa-right-to-bracket"></i>
            Login
        `;

    }

});


/* =========================================
   9. REGISTRATION - EMAIL OTP ONLY
========================================= */

registerForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    const fullName = document.getElementById("registerName").value.trim();
    const email = document.getElementById("registerEmail").value.trim();

    const password = document.getElementById("registerPassword").value;
    const confirmPassword = document.getElementById("confirmPassword").value;

    const button = registerForm.querySelector(".auth-button");

    if (!fullName || !email || !password || !confirmPassword) {

        showAuthMessage(
            registerMessage,
            "Please fill in all required fields."
        );

        return;
    }

    if (password !== confirmPassword) {

        showAuthMessage(
            registerMessage,
            "Passwords do not match."
        );

        return;
    }

    if (password.length < 8) {

        showAuthMessage(
            registerMessage,
            "Password must contain at least 8 characters."
        );

        return;
    }

    button.disabled = true;
    button.textContent = "Creating account...";

    try {

        const result = await sendFormData("/register", {
            full_name: fullName,
            email: email,
            password: password
        });

        if (result.success === false) {
            throw new Error(result.message || "Registration failed.");
        }

        showOTPForm(result.user_id);

        showAuthMessage(
            otpMessage,
            result.message || "Your OTP has been sent. Please check your email.",
            "success"
        );

    } catch (error) {

        showAuthMessage(
            registerMessage,
            error.message
        );

    } finally {

        button.disabled = false;
        button.innerHTML = `
            <i class="fa-solid fa-user-plus"></i>
            Create Account
        `;

    }

});


/* =========================================
   10. OTP VERIFICATION
========================================= */

otpForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    const userId = document.getElementById("otpUserId").value;
    const otp = document.getElementById("otpInput").value.trim();

    const button = otpForm.querySelector(".auth-button");

    if (!/^\d{6}$/.test(otp)) {

        showAuthMessage(
            otpMessage,
            "Please enter a valid 6-digit OTP."
        );

        return;
    }

    button.disabled = true;
    button.textContent = "Verifying...";

    try {

        const result = await sendFormData("/verify-otp", {
            user_id: userId,
            otp: otp
        });

        if (result.success === false) {
            throw new Error(result.message || "OTP verification failed.");
        }

        registerForm.reset();
        otpForm.reset();

        showLoginForm();

        showAuthMessage(
            loginMessage,
            result.message || "Account verified successfully! Please login.",
            "success"
        );

    } catch (error) {

        showAuthMessage(
            otpMessage,
            error.message
        );

    } finally {

        button.disabled = false;
        button.innerHTML = `
            <i class="fa-solid fa-shield-check"></i>
            Verify OTP
        `;

    }

});


/* =========================================
   11. LOGIN / REGISTER NAVIGATION
========================================= */

document.getElementById("showRegister").addEventListener("click", function (event) {

    event.preventDefault();

    showRegisterForm();

});


document.getElementById("showLogin").addEventListener("click", function (event) {

    event.preventDefault();

    showLoginForm();

});


document.getElementById("backToLogin").addEventListener("click", function (event) {

    event.preventDefault();

    otpForm.reset();

    showLoginForm();

});


/* =========================================
   12. LOGOUT
========================================= */

document.getElementById("logoutButton").addEventListener("click", async function () {

    const button = this;

    button.disabled = true;

    try {

        await fetch("/logout", {
            method: "POST",
            credentials: "same-origin"
        });

    } catch (error) {

        console.error("Logout request failed:", error);

    } finally {

        hideGeminiAnalysis();

        historyList.innerHTML = "";
        historyMessage.textContent = "";

        showAuthentication();
        showLoginForm();

        button.disabled = false;

    }

});


/* =========================================
   13. COLLECT PROFILE FEATURES
========================================= */

function collectProfileData() {

    return {

        "profile pic": Number(
            document.getElementById("profile_pic").value
        ),

        "nums/length username": Number(
            document.getElementById("username_ratio").value
        ),

        "fullname words": Number(
            document.getElementById("fullname_words").value
        ),

        "nums/length fullname": Number(
            document.getElementById("fullname_ratio").value
        ),

        "name==username": Number(
            document.getElementById("name_username").value
        ),

        "description length": Number(
            document.getElementById("description_length").value
        ),

        "external URL": Number(
            document.getElementById("external_url").value
        ),

        "private": Number(
            document.getElementById("private").value
        ),

        "#posts": Number(
            document.getElementById("posts").value
        ),

        "#followers": Number(
            document.getElementById("followers").value
        ),

        "#follows": Number(
            document.getElementById("following").value
        )

    };

}


/* =========================================
   14. SHOW LOADING STATE
========================================= */

function showLoading() {

    hideGeminiAnalysis();

    resultPlaceholder.style.display = "none";

    resultDiv.style.display = "block";
    resultDiv.style.backgroundColor = "rgba(79, 140, 255, 0.10)";
    resultDiv.style.color = "#75a5ff";
    resultDiv.style.border = "1px solid rgba(79, 140, 255, 0.25)";

    resultDiv.innerHTML = `
        <div style="padding: 12px;">

            <i class="fa-solid fa-spinner fa-spin"
               style="font-size: 27px; margin-bottom: 13px;">
            </i>

            <div>Analyzing Profile...</div>

            <p style="font-size: 10px; font-weight: 400;
                      margin-top: 8px; color: #9aabc3;">

                Machine learning and Gemini AI are processing the profile.

            </p>

        </div>
    `;

}


/* =========================================
   15. SHOW PREDICTION RESULT
========================================= */

function showPrediction(result) {

    const isFake = result.prediction === "Fake Profile";
    const confidence = Number(result.confidence);

    resultDiv.style.display = "block";

    resultDiv.style.backgroundColor = isFake
        ? "rgba(251, 113, 133, 0.10)"
        : "rgba(40, 219, 165, 0.10)";

    resultDiv.style.color = isFake ? "#fb7185" : "#28dba5";

    resultDiv.style.border = isFake
        ? "1px solid rgba(251, 113, 133, 0.3)"
        : "1px solid rgba(40, 219, 165, 0.3)";


    const explanations = Array.isArray(result.explanation)
        ? result.explanation
        : [];


    const explanationHTML = explanations.map(item => {

        const positive = Number(item.shap_value) > 0;
        const feature = escapeHTML(item.feature);
        const impact = escapeHTML(item.impact);

        const shapValue = Number(item.shap_value);
        const formattedValue = Number.isFinite(shapValue)
            ? shapValue.toFixed(4)
            : "N/A";

        return `

            <div style="
                display: flex;
                justify-content: space-between;
                align-items: center;
                gap: 12px;
                padding: 12px 0;
                border-bottom: 1px solid rgba(148,163,184,0.15);
                color: #dbe7f5;
                font-size: 11px;
            ">

                <div>

                    <strong>${feature}</strong>

                    <div style="
                        color: ${positive ? "#fb7185" : "#28dba5"};
                        font-size: 10px;
                        margin-top: 5px;
                    ">

                        ${impact}

                    </div>

                </div>

                <strong style="color: #ffffff;">
                    ${formattedValue}
                </strong>

            </div>

        `;

    }).join("");


    resultDiv.innerHTML = `

        <div style="padding: 12px;">

            <div style="font-size: 34px; margin-bottom: 12px;">

                <i class="fa-solid ${
                    isFake
                        ? "fa-triangle-exclamation"
                        : "fa-circle-check"
                }"></i>

            </div>

            <div style="font-size: 18px; font-weight: 700;">
                ${isFake ? "Potential Fake Profile" : "Likely Real Profile"}
            </div>

            <div style="font-size: 11px; margin-top: 8px; opacity: 0.85;">
                Model Prediction: ${escapeHTML(result.prediction)}
            </div>

            <div style="margin-top: 22px;">

                <div style="
                    display: flex;
                    justify-content: space-between;
                    font-size: 11px;
                    margin-bottom: 9px;
                ">

                    <span>Model Confidence</span>
                    <strong>${confidence.toFixed(2)}%</strong>

                </div>

                <div style="
                    height: 7px;
                    background: #26364d;
                    border-radius: 20px;
                    overflow: hidden;
                ">

                    <div style="
                        height: 100%;
                        width: ${Math.min(100, Math.max(0, confidence))}%;
                        background: ${isFake ? "#fb7185" : "#28dba5"};
                        border-radius: 20px;
                    "></div>

                </div>

            </div>

            <div style="margin-top: 25px; text-align: left;">

                <h4 style="
                    color: #ffffff;
                    font-size: 13px;
                    margin-bottom: 5px;
                ">

                    <i class="fa-solid fa-brain"></i>
                    Why this prediction?

                </h4>

                <p style="
                    font-size: 10px;
                    color: #9aabc3;
                    margin-bottom: 12px;
                ">

                    Top five features influencing the Fake-class prediction.

                </p>

                ${explanationHTML || "<p>No explanation available.</p>"}

            </div>

            <p style="
                font-size: 9px;
                line-height: 1.7;
                margin-top: 17px;
                color: #9aabc3;
            ">

                Model confidence is a prediction probability, not verified
                account authenticity. SHAP values show feature contributions,
                not proof of account authenticity.

            </p>

        </div>

    `;

    showGeminiAnalysis(result);

}


/* =========================================
   16. SHOW PREDICTION ERRORS
========================================= */

function showError(message) {

    hideGeminiAnalysis();

    resultPlaceholder.style.display = "none";

    resultDiv.style.display = "block";
    resultDiv.style.backgroundColor = "rgba(251, 113, 133, 0.10)";
    resultDiv.style.color = "#fb7185";
    resultDiv.style.border = "1px solid rgba(251, 113, 133, 0.3)";

    resultDiv.textContent = "Analysis Error: " + message;

}


/* =========================================
   17. PREDICTION HISTORY - DATE FORMAT
========================================= */

function formatHistoryDate(dateValue) {

    if (!dateValue) {
        return "Date unavailable";
    }

    const date = new Date(
        String(dateValue).replace(" ", "T") + "Z"
    );

    if (Number.isNaN(date.getTime())) {
        return escapeHTML(dateValue);
    }

    return date.toLocaleString("en-IN", {
        day: "2-digit",
        month: "short",
        year: "numeric",
        hour: "2-digit",
        minute: "2-digit",
        hour12: true
    });

}


/* =========================================
   18. PREDICTION HISTORY - DISPLAY PROFILE
========================================= */

function displayHistoryProfile(profileData) {

    if (
        !profileData ||
        typeof profileData !== "object" ||
        Array.isArray(profileData)
    ) {
        return "<p>Profile details unavailable.</p>";
    }

    const featureLabels = [
        ["profile pic", "Profile Picture"],
        ["nums/length username", "Username Digit Ratio"],
        ["fullname words", "Full Name Words"],
        ["nums/length fullname", "Full Name Digit Ratio"],
        ["name==username", "Name Matches Username"],
        ["description length", "Description Length"],
        ["external URL", "External URL"],
        ["private", "Private Account"],
        ["#posts", "Number of Posts"],
        ["#followers", "Number of Followers"],
        ["#follows", "Number of Following"]
    ];

    const rows = featureLabels.map(([key, label]) => {

        const value = profileData[key] ?? "N/A";

        return `
            <div style="
                display:flex;
                justify-content:space-between;
                gap:12px;
                padding:8px 0;
                border-bottom:1px solid rgba(148,163,184,0.12);
                font-size:12px;
            ">
                <span style="color:#9aabc3;">
                    ${escapeHTML(label)}
                </span>

                <strong style="color:#dbe7f5;">
                    ${escapeHTML(value)}
                </strong>
            </div>
        `;

    }).join("");

    return `
        <div style="
            margin-top:16px;
            padding:14px;
            border-radius:10px;
            background:rgba(15,23,42,0.35);
        ">

            <h4 style="
                color:#ffffff;
                margin-bottom:8px;
                font-size:13px;
            ">
                <i class="fa-solid fa-user"></i>
                Analyzed Profile Details
            </h4>

            ${rows}

        </div>
    `;

}


/* =========================================
   19. PREDICTION HISTORY - DISPLAY RECORDS
========================================= */

function displayPredictionHistory(records) {

    if (!Array.isArray(records) || records.length === 0) {

        historyList.innerHTML = "";

        historyMessage.textContent =
            "No prediction history found. Analyze a profile to create your first record.";

        return;
    }

    historyMessage.textContent =
        `Showing ${records.length} previous prediction${records.length === 1 ? "" : "s"}.`;

    historyList.innerHTML = records.map(record => {

        const isFake = record.prediction === "Fake Profile";
        const confidence = Number(record.confidence);

        const safeConfidence = Number.isFinite(confidence)
            ? Math.min(100, Math.max(0, confidence))
            : 0;

        const predictionColor = isFake ? "#fb7185" : "#28dba5";

        const predictionIcon = isFake
            ? "fa-triangle-exclamation"
            : "fa-circle-check";

        const date = formatHistoryDate(record.created_at);

        const profileHTML = displayHistoryProfile(record.profile_data);

        const aiReport = typeof record.ai_analysis === "string"
            ? record.ai_analysis
            : "";

        const aiHTML = aiReport.trim()
            ? `
                <details style="margin-top:14px;">
                    <summary style="
                        cursor:pointer;
                        color:#a78bfa;
                        font-size:12px;
                        font-weight:600;
                    ">
                        <i class="fa-solid fa-brain"></i>
                        View Gemini AI Report
                    </summary>

                    <div style="
                        margin-top:12px;
                        padding:14px;
                        border-radius:10px;
                        background:rgba(139,92,246,0.08);
                        border:1px solid rgba(139,92,246,0.2);
                        color:#dbe7f5;
                        font-size:12px;
                        line-height:1.7;
                        white-space:pre-wrap;
                        overflow-wrap:anywhere;
                    ">${escapeHTML(aiReport)}</div>
                </details>
            `
            : "";

        return `

            <article style="
                margin-top:18px;
                padding:20px;
                border-radius:14px;
                background:rgba(30,41,59,0.55);
                border:1px solid rgba(148,163,184,0.18);
            ">

                <div style="
                    display:flex;
                    justify-content:space-between;
                    align-items:flex-start;
                    gap:12px;
                    flex-wrap:wrap;
                ">

                    <div>

                        <h3 style="
                            color:${predictionColor};
                            font-size:16px;
                            margin-bottom:8px;
                        ">

                            <i class="fa-solid ${predictionIcon}"></i>
                            ${escapeHTML(record.prediction)}

                        </h3>

                        <p style="
                            color:#9aabc3;
                            font-size:11px;
                        ">

                            <i class="fa-regular fa-calendar"></i>
                            ${escapeHTML(date)}

                        </p>

                    </div>

                    <div style="
                        padding:8px 12px;
                        border-radius:8px;
                        background:rgba(79,140,255,0.10);
                        color:#75a5ff;
                        font-size:12px;
                        font-weight:600;
                    ">

                        Confidence: ${safeConfidence.toFixed(2)}%

                    </div>

                </div>


                <div style="
                    height:6px;
                    margin-top:16px;
                    background:#26364d;
                    border-radius:20px;
                    overflow:hidden;
                ">

                    <div style="
                        height:100%;
                        width:${safeConfidence}%;
                        background:${predictionColor};
                        border-radius:20px;
                    "></div>

                </div>


                ${profileHTML}

                ${aiHTML}

                <p style="
                    color:#64748b;
                    font-size:10px;
                    margin-top:14px;
                ">
                    Prediction ID: ${escapeHTML(record.id)}
                </p>

            </article>

        `;

    }).join("");

}


/* =========================================
   20. PREDICTION HISTORY - LOAD FROM API
========================================= */

async function loadPredictionHistory() {

    historyMessage.textContent = "Loading prediction history...";
    historyList.innerHTML = "";

    if (refreshHistoryButton) {
        refreshHistoryButton.disabled = true;
    }

    try {

        const response = await fetch("/history", {
            method: "GET",
            credentials: "same-origin"
        });

        const data = await getResponseData(response);

        if (data.success !== true || !Array.isArray(data.history)) {
            throw new Error("Invalid history response from server.");
        }

        displayPredictionHistory(data.history);

    } catch (error) {

        console.error("History loading error:", error);

        if (
            error.message.toLowerCase().includes("not authenticated") ||
            error.message.toLowerCase().includes("unauthorized")
        ) {

            historyMessage.textContent =
                "Your session has expired. Please login again.";

        } else {

            historyMessage.textContent =
                "Unable to load prediction history. Please try again.";

        }

    } finally {

        if (refreshHistoryButton) {
            refreshHistoryButton.disabled = false;
        }

    }

}


/* =========================================
   21. REFRESH HISTORY BUTTON
========================================= */

if (refreshHistoryButton) {

    refreshHistoryButton.addEventListener("click", function () {

        loadPredictionHistory();

    });

}


/* =========================================
   22. HANDLE PROFILE ANALYSIS
========================================= */

profileForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    if (!profileForm.checkValidity()) {

        profileForm.reportValidity();

        return;

    }

    const profileData = collectProfileData();

    showLoading();

    analyzeButton.disabled = true;

    analyzeButton.innerHTML = `
        <i class="fa-solid fa-spinner fa-spin"></i>
        Analyzing...
    `;

    try {

        const response = await fetch("/predict", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            credentials: "same-origin",

            body: JSON.stringify(profileData)

        });

        const result = await getResponseData(response);

        if (
            typeof result.confidence !== "number" ||
            !Number.isFinite(result.confidence) ||
            result.confidence < 0 ||
            result.confidence > 100 ||
            !["Real Profile", "Fake Profile"].includes(result.prediction)
        ) {

            throw new Error("Invalid prediction response from server.");

        }

        showPrediction(result);

        // Refresh history after successful prediction.
        loadPredictionHistory();

    } catch (error) {

        if (error.message.includes("Not authenticated")) {

            showAuthentication();
            showLoginForm();

            showAuthMessage(
                loginMessage,
                "Your session has expired. Please login again."
            );

        } else {

            showError(error.message);

        }

    } finally {

        analyzeButton.disabled = false;

        analyzeButton.innerHTML = `
            <i class="fa-solid fa-shield-halved"></i>
            Analyze Profile
            <i class="fa-solid fa-arrow-right"></i>
        `;

    }

});


/* =========================================
   23. RESET PROFILE FORM
========================================= */

profileForm.addEventListener("reset", function () {

    setTimeout(function () {

        resultDiv.innerHTML = "";
        resultDiv.style.display = "none";

        resultPlaceholder.style.display = "block";

        resultDiv.style.backgroundColor = "";
        resultDiv.style.color = "";
        resultDiv.style.border = "";

        hideGeminiAnalysis();

    }, 0);

});


/* =========================================
   24. START APPLICATION
========================================= */

hideGeminiAnalysis();

checkLoginSession();
