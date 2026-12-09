
const imageA = document.getElementById("imageA");
const imageB = document.getElementById("imageB");

const submitButton = document.getElementById("submitButton");

const progressSection = document.getElementById("progressSection");
const progressTitle = document.getElementById("progressTitle");
const progressMessage = document.getElementById("progressMessage");
const progressBar = document.getElementById("progressBar");
const statusBadge = document.getElementById("statusBadge");

const resultMessage = document.getElementById("resultMessage");
const newAnalysisButton = document.getElementById("newAnalysisButton");

let currentJobId = null;

const MAX_SIZE = 10 * 1024 * 1024;

const ALLOWED_TYPES = [
    "image/jpeg",
    "image/png",
    "image/webp"
];


function updatePreview(file, imageElement, placeholder) {
    const preview = document.getElementById(imageElement);
    const emptyState = document.getElementById(placeholder);

    if (!file) {
        preview.classList.add("hidden");
        emptyState.classList.remove("hidden");
        preview.removeAttribute("src");
        return;
    }

    const imageURL = URL.createObjectURL(file);

    preview.src = imageURL;
    preview.classList.remove("hidden");
    emptyState.classList.add("hidden");
}


function updateSubmitButton() {
    submitButton.disabled = !(imageA.files.length && imageB.files.length);
}


function validateImage(file) {
    if (!file) {
        return "Please select an image.";
    }

    if (!ALLOWED_TYPES.includes(file.type)) {
        return "Please select a JPG, PNG, or WebP image.";
    }

    if (file.size > MAX_SIZE) {
        return "Each image must be 10 MB or smaller.";
    }

    return null;
}


imageA.addEventListener("change", () => {
    const file = imageA.files[0];

    if (file) {
        const error = validateImage(file);

        if (error) {
            alert(error);
            imageA.value = "";
        }
    }

    updatePreview(
        imageA.files[0],
        "previewA",
        "placeholderA"
    );

    updateSubmitButton();
});


imageB.addEventListener("change", () => {
    const file = imageB.files[0];

    if (file) {
        const error = validateImage(file);

        if (error) {
            alert(error);
            imageB.value = "";
        }
    }

    updatePreview(
        imageB.files[0],
        "previewB",
        "placeholderB"
    );

    updateSubmitButton();
});


document.getElementById("removeA").addEventListener("click", () => {
    imageA.value = "";

    updatePreview(null, "previewA", "placeholderA");

    document.getElementById("removeA").classList.add("hidden");

    updateSubmitButton();
});


document.getElementById("removeB").addEventListener("click", () => {
    imageB.value = "";

    updatePreview(null, "previewB", "placeholderB");

    document.getElementById("removeB").classList.add("hidden");

    updateSubmitButton();
});


imageA.addEventListener("change", () => {
    document.getElementById("removeA").classList.toggle(
        "hidden",
        !imageA.files.length
    );
});


imageB.addEventListener("change", () => {
    document.getElementById("removeB").classList.toggle(
        "hidden",
        !imageB.files.length
    );
});


function showProgress() {
    progressSection.classList.remove("hidden");

    progressSection.scrollIntoView({
        behavior: "smooth",
        block: "center"
    });
}


function setStatus(status, stage) {
    statusBadge.textContent = status.replaceAll("_", " ");

    progressMessage.textContent = stage;

    if (status === "queued") {
        progressBar.style.width = "10%";
    } else if (status === "processing") {
        progressBar.style.width = "55%";
    } else if (status === "awaiting_pipeline") {
        progressBar.style.width = "100%";
    } else if (status === "failed") {
        progressBar.style.width = "100%";
    }
}


submitButton.addEventListener("click", async () => {
    const fileA = imageA.files[0];
    const fileB = imageB.files[0];

    const errorA = validateImage(fileA);
    const errorB = validateImage(fileB);

    if (errorA || errorB) {
        alert(errorA || errorB);
        return;
    }

    const formData = new FormData();

    formData.append("image_a", fileA);
    formData.append("image_b", fileB);

    submitButton.disabled = true;
    submitButton.textContent = "Submitting...";

    showProgress();

    progressTitle.textContent = "Submitting your images";

    resultMessage.classList.add("hidden");
    newAnalysisButton.classList.add("hidden");

    setStatus("queued", "Uploading your medication images...");

    try {
        const response = await fetch("/api/analyze", {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(
                data.detail || "Unable to submit images."
            );
        }

        currentJobId = data.job_id;

        progressTitle.textContent = "Analysis request submitted";

        setStatus(
            data.status,
            "Your images have been received. Checking background processing..."
        );

        checkJobStatus();

    } catch (error) {
        progressTitle.textContent = "Submission failed";

        statusBadge.textContent = "Error";

        progressMessage.textContent = error.message;

        resultMessage.classList.remove("hidden");
        resultMessage.textContent =
            "Please check your connection and try again.";

        newAnalysisButton.classList.remove("hidden");

        submitButton.disabled = false;
        submitButton.textContent = "Submit for analysis →";
    }
});


async function checkJobStatus() {
    if (!currentJobId) {
        return;
    }

    try {
        const response = await fetch(
            `/api/jobs/${currentJobId}`
        );

        const job = await response.json();

        if (!response.ok) {
            throw new Error(
                job.detail || "Unable to retrieve job status."
            );
        }

        setStatus(job.status, job.stage);

        if (job.status === "queued" || job.status === "processing") {
            setTimeout(checkJobStatus, 1500);
            return;
        }

        if (job.status === "awaiting_pipeline") {
            progressTitle.textContent = "Images received";

            resultMessage.textContent =
                "Your images were successfully uploaded and processed by the background job handler. " +
                "The medication identification and chemical research pipeline has not yet been connected.";

            resultMessage.classList.remove("hidden");

        } else if (job.status === "failed") {
            progressTitle.textContent = "Processing failed";

            resultMessage.textContent =
                job.error || "An unexpected processing error occurred.";

            resultMessage.classList.remove("hidden");
        }

        newAnalysisButton.classList.remove("hidden");

        submitButton.disabled = false;
        submitButton.textContent = "Submit for analysis →";

    } catch (error) {
        progressTitle.textContent = "Unable to retrieve status";

        progressMessage.textContent = error.message;

        setTimeout(checkJobStatus, 3000);
    }
}


newAnalysisButton.addEventListener("click", () => {
    imageA.value = "";
    imageB.value = "";

    updatePreview(null, "previewA", "placeholderA");
    updatePreview(null, "previewB", "placeholderB");

    document.getElementById("removeA").classList.add("hidden");
    document.getElementById("removeB").classList.add("hidden");

    progressSection.classList.add("hidden");

    resultMessage.classList.add("hidden");
    newAnalysisButton.classList.add("hidden");

    currentJobId = null;

    updateSubmitButton();

    window.scrollTo({
        top: 0,
        behavior: "smooth"
    });
});
