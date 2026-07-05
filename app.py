from flask import Flask, request, render_template, redirect, url_for, session
import os
import json
import fitz
import hashlib
import docx
from itertools import combinations

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 32 * 1024 * 1024  # 32 MB max upload
app.secret_key = 'plagiarism-detector-secret-key-2024'

ALLOWED_EXTENSIONS = {'pdf', 'docx'}
CACHE_FILE = 'results_cache.json'  # server-side cache, avoids 4KB cookie limit

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def save_results(results):
    with open(CACHE_FILE, 'w') as f:
        json.dump(results, f)


def load_results():
    if os.path.exists(CACHE_FILE):
        with open(CACHE_FILE, 'r') as f:
            return json.load(f)
    return []


def read_docx(file_path):
    doc = docx.Document(file_path)
    return ' '.join(para.text for para in doc.paragraphs)


def read_pdf(file_path):
    doc = fitz.open(file_path)
    return ''.join(page.get_text() for page in doc)


def read_document(file_path):
    if file_path.endswith('.docx'):
        return read_docx(file_path)
    elif file_path.endswith('.pdf'):
        return read_pdf(file_path)
    return ''


def get_hashed_shingles(text, shingle_size=5):
    words = text.split()
    shingles = [' '.join(words[i:i + shingle_size]) for i in range(len(words) - shingle_size + 1)]
    return set(hashlib.sha256(s.encode()).hexdigest() for s in shingles)


def jaccard_similarity(set1, set2):
    intersection = len(set1 & set2)
    union = len(set1 | set2)
    return intersection / union if union != 0 else 0


@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        uploaded_files = request.files.getlist('docs[]')
        file_paths = []

        for doc in uploaded_files:
            if doc and doc.filename and allowed_file(doc.filename):
                filename = os.path.basename(doc.filename)
                doc_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                doc.save(doc_path)
                file_paths.append(doc_path)

        if len(file_paths) < 2:
            return render_template('index.html', results=[], error='Please upload at least 2 valid PDF or DOCX files.')

        # Compute shingles
        docs_shingles = {}
        for path in file_paths:
            content = read_document(path)
            docs_shingles[path] = get_hashed_shingles(content)

        # Compute pairwise similarity
        results = []
        for (f1, s1), (f2, s2) in combinations(docs_shingles.items(), 2):
            sim = jaccard_similarity(s1, s2) * 100
            results.append({
                'file1': os.path.basename(f1),
                'file2': os.path.basename(f2),
                'similarity': sim
            })

        # Save to server-side cache (avoids Flask session 4KB cookie limit)
        save_results(results)

        # Clean up uploaded files
        for path in file_paths:
            os.remove(path)

        return redirect(url_for('index'))

    results = load_results()
    return render_template('index.html', results=results)


@app.route('/sociogram')
def sociogram():
    results = load_results()
    return render_template('sociogram.html', results=results)


if __name__ == '__main__':
    app.run(debug=True)
