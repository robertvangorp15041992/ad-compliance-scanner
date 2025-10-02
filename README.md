# Ad-Compliance Scanner

Een AI-powered webapplicatie voor het analyseren van gezondheidsclaims in advertenties volgens EU-regelgeving.

## 🎯 Overzicht

De Ad-Compliance Scanner helpt marketeers en compliance teams bij het controleren van advertenties op geautoriseerde gezondheidsclaims. De applicatie gebruikt AI (DeepSeek) om tekst uit afbeeldingen en video's te extraheren en deze te matchen tegen een database van geautoriseerde claims.

## ✨ Functies

- **Multi-format ondersteuning**: Upload afbeeldingen, video's, carrousels en ZIP-bestanden
- **AI-powered extractie**: OCR en speech-to-text voor volledige content analyse
- **Intelligente claim mapping**: DeepSeek AI matcht content tegen geautoriseerde claims
- **Risico assessment**: Automatische classificatie in toegestaan/on-hold/niet-toegestaan
- **Rapportage**: Gedetailleerde compliance rapporten met aanbevelingen
- **Multi-land ondersteuning**: Compliance check per doelmarkt

## 🏗️ Architectuur

- **Backend**: FastAPI (Python)
- **Database**: PostgreSQL
- **AI/ML**: DeepSeek API voor claim mapping
- **OCR**: Google Vision API (placeholder)
- **STT**: Whisper API (placeholder)
- **Frontend**: Jinja2 templates + TailwindCSS

## 📋 Vereisten

- Python 3.8+
- PostgreSQL 12+
- FFmpeg (voor video audio extractie)

## 🚀 Installatie

### 1. Clone het project

```bash
git clone <repository-url>
cd ad-compliance-scanner
```

### 2. Maak een virtuele omgeving

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# of
venv\\Scripts\\activate  # Windows
```

### 3. Installeer dependencies

```bash
pip install -r requirements.txt
```

### 4. Setup PostgreSQL database

```sql
CREATE DATABASE ad_compliance;
CREATE USER compliance_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE ad_compliance TO compliance_user;
```

### 5. Configureer environment variables

Maak een `.env` bestand:

```env
# Database configuratie
DB_HOST=localhost
DB_NAME=ad_compliance
DB_USER=compliance_user
DB_PASSWORD=your_password
DB_PORT=5432

# AI API keys
DEEPSEEK_API_KEY=your_deepseek_api_key
OPENAI_API_KEY=your_openai_api_key  # Voor Whisper
GOOGLE_VISION_API_KEY=your_google_vision_api_key  # Optioneel

# Applicatie configuratie
WHISPER_MODEL=whisper-1
```

### 6. Start de applicatie

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

De applicatie is nu beschikbaar op `http://localhost:8000`

## 📊 Database Setup

### Importeer claims data

Upload je `masterfile_claims.csv` via de web interface of gebruik de API:

```bash
curl -X POST "http://localhost:8000/import-csv" \
     -H "Content-Type: multipart/form-data" \
     -F "csv_file=@masterfile_claims.csv"
```

### CSV Format

Je CSV moet de volgende kolommen bevatten:
- `ingredient`: Ingrediënt naam
- `country`: Land code
- `claim`: Geautoriseerde claim tekst
- `dosage`: Toegestane dosering
- `Health claim pending European authorisation`: Boolean flag voor on-hold claims
- `claim use notes / disclaimers`: Disclaimer tekst
- `category`: Claim categorie
- `market overview`: Markt overzicht

## 🔧 API Endpoints

### Web Interface
- `GET /` - Upload formulier
- `POST /scan` - Start compliance scan
- `GET /report/{scan_id}` - Bekijk rapport
- `POST /import-csv` - Importeer claims data

### API Endpoints
- `GET /api/report/{scan_id}` - JSON rapport data
- `GET /api/countries` - Lijst van beschikbare landen
- `GET /health` - Health check

## 🤖 AI Integration

### DeepSeek Setup

1. Registreer bij [DeepSeek](https://platform.deepseek.com/)
2. Genereer een API key
3. Voeg toe aan je `.env` bestand

### Placeholder Implementaties

De volgende services zijn geïmplementeerd als placeholders:
- **Google Vision OCR**: Vervang met echte API calls
- **Whisper STT**: Vervang met echte API calls

## 📁 Project Structuur

```
ad-compliance-scanner/
├── main.py                 # FastAPI applicatie
├── db.py                   # Database manager
├── modules/
│   ├── ocr.py             # OCR processing
│   ├── stt.py             # Speech-to-text
│   ├── llm_mapper.py      # DeepSeek AI integration
│   └── compliance.py      # Compliance checking
├── templates/
│   ├── base.html          # Base template
│   ├── index.html         # Upload form
│   └── report.html        # Report view
├── static/
│   ├── uploads/           # Uploaded files
│   └── reports/           # Generated reports
├── requirements.txt       # Python dependencies
└── README.md             # Deze file
```

## 🔍 Gebruik

### 1. Upload Content

- Ga naar `http://localhost:8000`
- Upload afbeeldingen, video's of ZIP bestanden
- Voer tekst content in (headlines, ad copy, CTA)
- Selecteer doelmarkten

### 2. Scan Pipeline

De applicatie voert automatisch uit:
1. **OCR extractie** van afbeeldingen en video frames
2. **Speech-to-text** van video audio
3. **AI analyse** met DeepSeek voor claim mapping
4. **Compliance check** tegen database
5. **Rapport generatie** met risico assessment

### 3. Rapport Bekijken

Bekijk gedetailleerde resultaten:
- ✅ **Allowed**: Geautoriseerde claims
- ⚠️ **On-hold**: Claims die disclaimers vereisen
- 🚫 **Not allowed**: Niet-geautoriseerde claims

## 🛠️ Ontwikkeling

### Code Style

```bash
# Format code
black .

# Lint code
flake8 .
```

### Tests

```bash
pytest
```

### Debug Mode

```bash
uvicorn main:app --reload --log-level debug
```

## 🔒 Security

- Valideer alle uploads op file type en size
- Sanitize user input
- Gebruik HTTPS in productie
- Beperk API rate limits

## 🚀 Productie Deployment

### Docker (Aanbevolen)

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Environment Variables

Zet de volgende variabelen in je productie omgeving:
- Database credentials
- API keys
- Secret keys
- CORS settings

## 📈 Performance

- Gebruik Redis voor caching
- Implementeer Celery voor background tasks
- Optimaliseer database queries
- Gebruik CDN voor static files

## 🤝 Bijdragen

1. Fork het project
2. Maak een feature branch
3. Commit je changes
4. Push naar de branch
5. Open een Pull Request

## 📄 Licentie

Dit project is gelicenseerd onder de MIT License.

## 🆘 Support

Voor vragen of problemen:
1. Check de [Issues](link-to-issues) pagina
2. Lees de documentatie
3. Neem contact op met het team

## 🔮 Roadmap

- [ ] PDF rapport generatie
- [ ] Bulk scan functionaliteit
- [ ] Real-time notifications
- [ ] Advanced analytics dashboard
- [ ] Multi-language support
- [ ] API rate limiting
- [ ] User authentication
- [ ] Audit logging

---

**Gemaakt met ❤️ voor compliance teams wereldwijd**
