# Brain Tumor Prediction (VGG16)

Flask web application for MRI-related tumor classification workflows: patient and doctor accounts, tumor information pages, and upload endpoints that use a **Keras VGG16** backbone (ImageNet weights) on the `/prediction` route. A separate `/detection` route uses filename heuristics for demo images. Training and experiments live in the Jupyter notebook under `src/`.

**Disclaimer:** Outputs are for demonstration or research only and are not a substitute for professional medical diagnosis.

## Features

- Home, team, and contact pages
- Educational pages (glioma, meningioma, pituitary, craniopharyngioma, general brain tumor info)
- Patient and doctor registration, login, profiles, and profile updates
- MRI upload flows (`/prediction`, `/detection`) with MySQL logging for `mri_detection`
- Optional fine-tuned model: uncomment `load_model` in `app.py` and supply your weights path

## Tech stack

- **Backend:** Python 3, Flask, Flask-MySQLdb, Flask-WTF  
- **ML:** TensorFlow, Keras (VGG16), OpenCV, NumPy, scikit-image  
- **Database:** MySQL  
- **Frontend:** Jinja2 templates, static assets in `static/`

## Prerequisites

- Python 3.11+ (tested through 3.13)
- MySQL server and client libraries  
- On **macOS**, building `mysqlclient` often requires [Homebrew](https://brew.sh/) packages: `pkg-config` and `mysql`

## Setup

### 1. Clone and virtual environment

```bash
cd Brain_Tumor_Prediction_usingVGG16
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
```

### 2. Python dependencies

Install packages (adjust versions if needed for your platform):

```bash
pip install --upgrade pip
export PKG_CONFIG_PATH="/opt/homebrew/opt/mysql/lib/pkgconfig:$PKG_CONFIG_PATH"   # Apple Silicon Homebrew MySQL only
pip install flask Flask-MySQLdb flask-wtf werkzeug mysqlclient \
  opencv-python-headless numpy keras tensorflow pillow scikit-image certifi
```

On first run, Keras may download VGG16 weights. The app sets `SSL_CERT_FILE` and `REQUESTS_CA_BUNDLE` from **certifi** to reduce TLS issues on some Python/macOS installs.

### 3. MySQL database

Create the database and tables (defaults match `app.py`):

```bash
mysql -u root < schema.sql
```

If your MySQL user or password differs, edit the `MYSQL_*` settings in `app.py`:

```python
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = ''
app.config['MYSQL_DB'] = 'brain_tumor'
```

### 4. Run the application

From the project root:

```bash
source .venv/bin/activate
python app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in a browser. Development mode (`debug=True`) is enabled in `app.py`; use a production WSGI server for deployment.

## Project layout

| Path | Purpose |
|------|--------|
| `app.py` | Flask app, routes, VGG16 load, MySQL |
| `templates/` | HTML templates |
| `static/` | Images and uploads |
| `src/Brain_Tumor_Prediction.ipynb` | Model training and data pipeline |
| `schema.sql` | MySQL schema for `brain_tumor` |
| `labels.txt` | Class label names (pituitary, meningioma, notumor, glioma) |

## Class labels

Tumor-related labels used in code: **pituitary**, **meningioma**, **notumor**, **glioma** (see `labels.txt`).

## Publish to GitHub (public — [sumaiyabinterafiq97](https://github.com/sumaiyabinterafiq97))

### Create the repository on GitHub

1. Sign in as **sumaiyabinterafiq97**.
2. Click the **+** menu (top right) → **New repository**.
3. Set the name, for example **`Brain-Tumor-Prediction-using-VGG16`**.
4. Choose **Public**.
5. **Do not** add a README, `.gitignore`, or license on this screen (your project already has them).
6. Create the repository.

### Push from your machine

On your computer, open a terminal in the **folder that contains `app.py`**, `templates/`, and `static/` (your full project).

Ensure [`.gitignore`](.gitignore) is committed so large files (for example `*.keras`, `src/model/`) are not pushed—GitHub blocks files over **100 MB**.

```bash
cd /path/to/Brain_Tumor_Prediction_usingVGG16

# If this folder is not a Git repo yet:
git init -b main

git add .
git commit -m "Initial commit: Brain Tumor Prediction (VGG16) Flask app"

# If you already had another remote (e.g. different account), remove it first:
# git remote remove origin

git remote add origin https://github.com/sumaiyabinterafiq97/Brain-Tumor-Prediction-using-VGG16.git
git push -u origin main
```

Use the **exact** repository URL GitHub shows after you create it if you pick a different name.

### Using GitHub CLI (`gh`)

If you use [GitHub CLI](https://cli.github.com/) and are logged in as **sumaiyabinterafiq97** (`gh auth status`):

```bash
cd /path/to/Brain_Tumor_Prediction_usingVGG16
# If not already a repo: git init -b main
git add .
git commit -m "Initial commit: Brain Tumor Prediction (VGG16) Flask app"
gh repo create Brain-Tumor-Prediction-using-VGG16 --public --source=. --remote=origin --push
```

### Trained weights not in Git

Large checkpoints are ignored by default. To share them, upload them to a [GitHub Release](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases), use [Git LFS](https://git-lfs.com/), or document how to train or download them (see `src/Brain_Tumor_Prediction.ipynb`).

## License

Add your license here if the repository is public.
