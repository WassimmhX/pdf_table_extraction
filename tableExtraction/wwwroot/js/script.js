const inputFile = document.getElementById("input-file");
const dropArea = document.getElementById("img-view");
const filewrapper = document.getElementById("filewrapper");
const startBtn = document.getElementById("downloadButton")
const page = document.querySelector('.download-page');
const openPage = document.getElementById("openPage");
const downloadButtonText = document.getElementById("downloadButtonText");
const downloadButtonImg = document.getElementById("downloadButtonImg");
const waitMes = document.getElementById("waitMes");
openPage.addEventListener("click", () => { page.style.bottom = "0px"; page.style.bottom = "0px"; })
startBtn.addEventListener('click', () => {
    waitPython();
});
const close = document.querySelector('.closebtn');
close.addEventListener('click', () => {
    page.style.bottom = "-100%"
});
const fileshow = (filename, filetype) => {
    const showfileboxElem = document.createElement("div");
    showfileboxElem.classList.add("showfilebox");
    const leftElem = document.createElement("div");
    leftElem.classList.add("left");
    const filetypeElem = document.createElement("span");
    filetypeElem.classList.add("filetype");
    filetypeElem.innerHTML = filetype;
    const filenameElem = document.createElement("h3");
    filenameElem.innerHTML = filename;
    leftElem.append(filetypeElem);
    leftElem.append(filenameElem);
    const rightElem = document.createElement("div");
    rightElem.classList.add("right");
    const crossElem = document.createElement("span");
    crossElem.innerHTML = "X";
    crossElem.addEventListener("click", function () {
        const data = new FormData();
        data.append("filename", filename);
        fetch('/filename', {
            method: 'POST',
            body: data
        });
        showfileboxElem.style = "display:none;";
        setTimeout(function () { filewrapper.removeChild(showfileboxElem) }, 2000);
    })
    rightElem.append(crossElem);
    showfileboxElem.append(leftElem);
    showfileboxElem.append(rightElem);
    filewrapper.append(showfileboxElem);
}
inputFile.addEventListener("change", (e) => { uploadFile(e) });


async function uploadFile(event) {
    let filename = inputFile.files[0].name;
    inputFile.files[0];
    let filetype = filename.split(".").pop();
    fileshow(filename, filetype);
    //event.preventDefault();

    const files = inputFile.files;
    if (files.length === 0) {
        alert('Please select files to upload.');
        return;
    }

    const formData = new FormData();
    for (let i = 0; i < files.length; i++) {
        formData.append('files', files[i]);
    }
    console.log(formData);
    const response = await fetch('/upload', {
        method: 'POST',
        body: formData,
    });
};
dropArea.addEventListener("dragover", function (e) {
    e.preventDefault();
})
dropArea.addEventListener("drop", function (e) {
    e.preventDefault();
    inputFile.files = e.dataTransfer.files;
    uploadFile();
})
async function waitPython() {
    downloadButtonImg.hidden = false;
    downloadButtonText.hidden = true;
    waitMes.innerHTML = "please wait a moment";
    downloadButton.classList.add("button--loading");
    try {
        const response = await fetch("/runPython", {
            method: "POST",
            body: ""
        });

        if (!response.ok) {
            throw new Error("Network response was not ok " + response.statusText);
        }
        const data = await response.json();
        if (data[0] === "0") {
            waitMes.innerHTML = "";
            downloadButtonImg.hidden = true;
            downloadButtonText.hidden = false;
            setTimeout(()=>{alert("you need to put a pdf!!")},35);
            return "";
        }
        
        for (let i = 0; i < data.length; i++) {
            d = data[i].split(";");
            createDownloadElement(d[0], d[1], d[2]);
        }
        page.style.bottom = "0px";
        downloadButton.classList.remove("button--loading");
        waitMes.innerHTML = "";
        downloadButtonImg.hidden = true;
        downloadButtonText.hidden = false;
        openPage.hidden = false;
        return "";
    } catch (error) {
        console.error('Error executing Python script:', error);
        return null;
    }
}
function createDownloadElement(fileName, downloadLink, size) {
    const fileDiv = document.createElement('div');
    fileDiv.classList.add('file');

    const img = document.createElement('img');
    img.src = '../images/exel.jpg';
    fileDiv.appendChild(img);

    const filenamePara = document.createElement('p');
    filenamePara.classList.add('filetext');
    filenamePara.textContent = fileName;
    fileDiv.appendChild(filenamePara);
    const fileSize = document.createElement("small");
    fileSize.textContent = size;
    fileDiv.appendChild(fileSize);

    const downloadButton = document.createElement('button');
    downloadButton.classList.add('downloadbtn1');

    const downloadIcon = document.createElement('img');
    downloadIcon.src = '../images/bxs-download.svg';
    downloadIcon.classList.add('download-icon');
    downloadButton.appendChild(downloadIcon);
    downloadButton.setAttribute("data-file", fileName);
    downloadButton.addEventListener('click', function (e) {
        const fileName = e.currentTarget.getAttribute("data-file");
        if (fileName) {
            window.location.href = `/Home/DownloadResult?fileName=` + encodeURIComponent(fileName);
        } else {
            alert("No file name is associated with this button.");
        }
    })
    fileDiv.appendChild(downloadButton);
    downloadList = document.getElementById("downloadList");
    downloadList.appendChild(fileDiv);
}