# Automated PDF Table Extraction

A web-based application for extracting structured tables from PDF documents and exporting the results to Excel files.

This project combines an **ASP.NET MVC web interface** with a **Python-based OCR and table extraction pipeline**. Users can upload PDF files through the web application, run the extraction process, and download the generated Excel outputs.

> This project was originally developed during my AI & Web Development internship at SARTEX, with the objective of automating the extraction of tabular data from PDF documents.

---

## Overview

Many business documents contain important information inside PDF tables, but manually copying that data into spreadsheets is slow, repetitive, and error-prone.

This project automates that workflow by:

1. Accepting PDF files through a web interface.
2. Detecting table regions inside the PDF pages.
3. Applying OCR to extract text from detected table areas.
4. Reconstructing the table structure.
5. Exporting the extracted data into Excel files.

---

## Features

- PDF upload through an ASP.NET MVC interface
- Automatic table detection from PDF pages
- OCR-based text extraction using PaddleOCR
- Image preprocessing with OpenCV and PIL
- Table reconstruction using detected text boxes and spatial alignment
- Export of extracted tables to Excel files
- Download page for generated results
- Basic file management for uploaded documents and generated outputs

---

## Tech Stack

### Web Application

- ASP.NET MVC
- C#
- Razor Views
- HTML / CSS / JavaScript
- Bootstrap

### AI / OCR / Data Processing

- Python
- PaddleOCR
- TensorFlow
- OpenCV
- NumPy
- Pandas
- PyMuPDF
- pdf2image
- PIL / Pillow
- External object detection model for table localization

---

## Project Architecture

```text
pdf_table_extraction/
│
├── tableExtraction.sln
│
└── tableExtraction/
    │
    ├── Controllers/
    │   └── HomeController.cs
    │
    ├── Models/
    │
    ├── Views/
    │   ├── Home/
    │   └── Shared/
    │
    ├── wwwroot/
    │   ├── css/
    │   ├── js/
    │   ├── images/
    │   └── pythonProject/
    │       └── main.py
    │
    ├── Program.cs
    ├── appsettings.json
    └── tableExtraction.csproj
