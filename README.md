# 🚀 Ad-Compliance Scanner

AI-Powered Health Claim Analysis for EU Compliance

## 🌍 Features

- **Multi-Format Support**: Images, videos, carousels, ZIP files
- **AI-Powered Analysis**: OCR, Speech-to-Text, Claim Mapping
- **EU Compliance**: Health claim regulations and risk assessment
- **Multi-Language**: English, Spanish, German, French, Dutch
- **Modern UI**: ClaimSafer branding with smooth animations

## 🚀 Quick Deploy to Railway

### 1. Fork this Repository
Click the "Fork" button on GitHub

### 2. Deploy to Railway
1. Go to [Railway.app](https://railway.app)
2. Sign up with GitHub
3. Click "New Project" → "Deploy from GitHub repo"
4. Select your forked repository
5. Railway will auto-detect Python and deploy

### 3. Add PostgreSQL Database
1. In Railway dashboard, click "New" → "Database" → "PostgreSQL"
2. Railway will create a PostgreSQL database automatically
3. Copy the database connection details

### 4. Set Environment Variables
In Railway project settings, add these variables:
```
DB_HOST=<railway_postgres_host>
DB_NAME=<railway_postgres_name>
DB_USER=<railway_postgres_user>
DB_PASSWORD=<railway_postgres_password>
DB_PORT=<railway_postgres_port>
```

### 5. Import CSV Data
1. Go to Railway PostgreSQL dashboard
2. Use the built-in query tool
3. Import your `clean_claims.csv` data

## 🏃‍♂️ Local Development

### Prerequisites
- Python 3.9+
- PostgreSQL (optional - app works with mock data)

### Installation
```bash
git clone <your-repo>
cd ad-compliance-scanner
pip install -r requirements.txt
```

### Run Locally
```bash
uvicorn main:app --reload
```

Visit: http://localhost:8000

## 📁 Project Structure

```
ad-compliance-scanner/
├── main.py                 # FastAPI application
├── db.py                   # Database manager
├── translations.py         # Multi-language support
├── modules/               # AI processing modules
│   ├── ocr.py            # OCR processing
│   ├── stt.py            # Speech-to-text
│   ├── llm_mapper.py     # Claim mapping
│   └── compliance.py     # Compliance checking
├── templates/            # Jinja2 templates
│   ├── simple_base.html  # Base template
│   ├── index.html        # Upload form
│   └── report.html       # Results page
├── static/               # Static files
└── clean_claims.csv      # Sample compliance data
```

## 🌐 Multi-Language Support

The application supports 5 languages:
- 🇺🇸 English (default)
- 🇪🇸 Español
- 🇩🇪 Deutsch  
- 🇫🇷 Français
- 🇳🇱 Nederlands

Switch languages using the dropdown in the navigation.

## 🎨 Styling

Built with ClaimSafer branding:
- Custom color palette (#213B4E, #5F66D3)
- Smooth animations and transitions
- Professional B2B design
- Responsive layout

## 📊 CSV Data Format

Your compliance data should be in this format:
```csv
ingredient,country,claim,regulation,risk_level
vitamin_c,netherlands,boosts immunity,EU_1924_2006,low
protein,germany,builds muscle,EU_1924_2006,medium
```

## 🔧 Configuration

Set these environment variables:
- `DB_HOST`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_PORT` - Database connection
- `GOOGLE_VISION_API_KEY` - For OCR (optional)
- `DEEPSEEK_API_KEY` - For AI processing (optional)

## 📝 License

MIT License - feel free to use and modify!