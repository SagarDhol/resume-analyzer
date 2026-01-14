# Resume Screening System

A production-ready AI-powered resume screening and matching system built with FastAPI, LangChain, and Groq LLM. This system enables recruiters to automatically score and rank candidate resumes against job requirements using advanced NLP and machine learning techniques.

## 🎯 Features

- **Job Management**: Complete CRUD operations for job postings
- **Resume Upload**: Support for PDF and DOCX formats with automatic text extraction
- **AI-Powered Matching**: Multi-dimensional scoring algorithm combining:
  - Skills matching (keyword + semantic similarity)
  - Experience level comparison
  - Education qualification matching
  - Overall role similarity
- **LLM-Generated Insights**: Groq LLM provides human-readable explanations, missing skills analysis, and hiring recommendations
- **Vector Search**: FAISS-based semantic search for resume similarity
- **RESTful API**: Clean, well-documented API with OpenAPI/Swagger support
- **Production-Ready**: Comprehensive logging, error handling, and authentication

## 🏗️ Architecture

### System Design

```
┌─────────────┐
│   FastAPI   │  ← API Layer (Routes, Middleware, Auth)
└──────┬──────┘
       │
┌──────┴──────────────────────────────────────┐
│                                              │
│  ┌──────────────┐      ┌─────────────────┐  │
│  │   Services   │      │   Vector Store  │  │
│  │              │      │                 │  │
│  │ • Matching   │      │ • FAISS Index   │  │
│  │ • LLM        │      │ • Embeddings    │  │
│  └──────────────┘      └─────────────────┘  │
│                                              │
│  ┌──────────────┐      ┌─────────────────┐  │
│  │   Storage    │      │   Utilities     │  │
│  │              │      │                 │  │
│  │ • JSON DB    │      │ • Doc Parser    │  │
│  │ • File Store │      │ • Text Extract  │  │
│  └──────────────┘      └─────────────────┘  │
└──────────────────────────────────────────────┘
```

### Module Responsibilities

- **`app/api/routes/`**: API endpoints (jobs, resumes, matching, health)
- **`app/services/`**: Business logic (matching algorithm, LLM integration)
- **`app/models/`**: Data models (Job, Resume, MatchResult)
- **`app/schemas/`**: Pydantic request/response schemas
- **`app/storage/`**: Persistence layer (JSON DB, file storage)
- **`app/vectorstore/`**: FAISS vector store and embeddings
- **`app/utils/`**: Document parsing utilities
- **`app/core/`**: Core infrastructure (config, logging, exceptions, middleware)

## 🧠 Scoring Algorithm

The matching system uses a **weighted multi-dimensional approach**:

### 1. Skills Match (Default: 40%)
- **Keyword Matching (60%)**: Exact skill name matching from job requirements
- **Semantic Similarity (40%)**: Embedding-based similarity between skill sets
- Identifies missing required skills

### 2. Experience Match (Default: 30%)
- Extracts years of experience from resume using regex patterns
- Scoring:
  - Exact match or slightly over-qualified: 100%
  - Significantly over-qualified: 90% (potential flight risk)
  - Under-qualified: Penalty based on gap ratio

### 3. Education Match (Default: 20%)
- **Level Matching (70%)**: Hierarchical degree comparison (PhD > Masters > Bachelors)
- **Field Relevance (30%)**: Semantic similarity between required and actual education

### 4. Role Similarity (Default: 10%)
- Full job description vs. full resume embedding similarity
- Captures overall fit beyond specific criteria

### Final Score Calculation
```
Overall Score = (Skills × 0.4) + (Experience × 0.3) + (Education × 0.2) + (Role Similarity × 0.1)
```

**Note**: Weightage is customizable per job posting.

### Recommendation Tiers
- **Strong Fit**: Score ≥ 75
- **Good Fit**: Score ≥ 55
- **Weak Fit**: Score < 55

## 🤖 LLM Integration

### Design Philosophy
**LLM is used ONLY for explanation generation, NOT for raw scoring.**

This ensures:
- ✅ Consistent, reproducible scores
- ✅ Fast processing
- ✅ Cost-effective operation
- ✅ Transparent scoring logic

### LangChain Usage

**LLM Service** (`app/services/llm_service.py`):
- Uses `langchain-groq` for Groq API integration
- Model: `llama-3.1-70b-versatile`
- Temperature: 0.3 (balanced creativity/consistency)

**Explanation Chain**:
- Input: Job details, resume text, calculated scores
- Output: Structured analysis with:
  - Candidate strengths summary
  - Missing skills list
  - Hiring recommendation

**Prompt Template** (`app/services/prompts/match_explanation.py`):
- System prompt defines expert HR analyst role
- User prompt provides context and requests structured output
- Version-controlled and config-driven

## 📦 Tech Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Backend** | Python 3.11 | Core language |
| **Framework** | FastAPI | Async web framework |
| **LLM** | Groq (LLaMA 3.1) | Text generation |
| **LLM Orchestration** | LangChain | LLM integration |
| **Embeddings** | sentence-transformers | Semantic similarity |
| **Vector DB** | FAISS | Similarity search |
| **Document Parsing** | PyPDF2, python-docx | Resume extraction |
| **Config** | pydantic-settings | Environment management |
| **Storage** | JSON files | Lightweight persistence |

## 🚀 Setup Instructions

### Prerequisites
- Python 3.11+
- Groq API key ([Get one here](https://console.groq.com))

### Installation

1. **Clone the repository**
```bash
cd /Users/techverito/ai/resume-analyzer
```

2. **Create virtual environment**
```bash
python3.11 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment**
```bash
cp .env.example .env
```

Edit `.env` and set your API keys:
```env
GROQ_API_KEY=your_groq_api_key_here
API_KEY=your_secure_api_key_here
```

5. **Run the server**
```bash
uvicorn app.main:app --reload --port 8000
```


 **Final Command**
cd /Users/techverito/ai/resume-analyzer/backend && source venv/bin/activate && uvicorn app.main:app --reload --port 8000

The API will be available at `http://localhost:8000`

- **API Documentation**: http://localhost:8000/docs
- **Alternative Docs**: http://localhost:8000/redoc

## 📚 API Documentation

### Authentication
All endpoints (except `/health` and `/docs`) require API key authentication:
```bash
-H "X-API-Key: your_api_key_here"
```

### Endpoints

#### Health Check
```bash
GET /health
```
**Response:**
```json
{
  "status": "healthy",
  "version": "1.0.0"
}
```

---

#### Create Job
```bash
POST /api/v1/jobs
Content-Type: application/json
X-API-Key: your_api_key_here

{
  "title": "Senior Python Developer",
  "description": "We are looking for an experienced Python developer with strong backend skills and cloud experience.",
  "required_skills": ["Python", "FastAPI", "PostgreSQL", "Docker"],
  "preferred_skills": ["AWS", "Kubernetes", "Redis"],
  "min_experience_years": 5,
  "required_education": "Bachelors in Computer Science or related field",
  "location": "Remote"
}
```

**Response (201):**
```json
{
  "id": "job_a1b2c3d4e5f6",
  "title": "Senior Python Developer",
  "description": "We are looking for...",
  "required_skills": ["Python", "FastAPI", "PostgreSQL", "Docker"],
  "preferred_skills": ["AWS", "Kubernetes", "Redis"],
  "min_experience_years": 5,
  "required_education": "Bachelors in Computer Science or related field",
  "location": "Remote",
  "weightage": {
    "skills": 0.4,
    "experience": 0.3,
    "education": 0.2,
    "role_similarity": 0.1
  },
  "created_at": "2024-01-13T12:00:00",
  "updated_at": "2024-01-13T12:00:00"
}
```

---

#### List Jobs
```bash
GET /api/v1/jobs?page=1&page_size=50
X-API-Key: your_api_key_here
```

**Response (200):**
```json
{
  "jobs": [...],
  "total": 10,
  "page": 1,
  "page_size": 50
}
```

---

#### Get Job
```bash
GET /api/v1/jobs/{job_id}
X-API-Key: your_api_key_here
```

---

#### Update Job
```bash
PUT /api/v1/jobs/{job_id}
Content-Type: application/json
X-API-Key: your_api_key_here

{
  "title": "Lead Python Developer",
  "min_experience_years": 7
}
```

---

#### Delete Job
```bash
DELETE /api/v1/jobs/{job_id}
X-API-Key: your_api_key_here
```
**Response (204):** No content

---

#### Upload Resume
```bash
POST /api/v1/jobs/{job_id}/resumes
Content-Type: multipart/form-data
X-API-Key: your_api_key_here

file=@john_doe_resume.pdf
```

**Response (201):**
```json
{
  "id": "resume_x7y8z9a0b1c2",
  "job_id": "job_a1b2c3d4e5f6",
  "filename": "john_doe_resume.pdf",
  "file_path": "/data/uploads/job_a1b2c3d4e5f6/resume_x7y8z9a0b1c2.pdf",
  "created_at": "2024-01-13T12:05:00"
}
```

---

#### List Resumes for Job
```bash
GET /api/v1/jobs/{job_id}/resumes
X-API-Key: your_api_key_here
```

---

#### Match Resume to Job
```bash
POST /api/v1/jobs/{job_id}/resumes/{resume_id}/match
X-API-Key: your_api_key_here
```

**Response (201):**
```json
{
  "id": "match_m1n2o3p4q5r6",
  "resume_id": "resume_x7y8z9a0b1c2",
  "job_id": "job_a1b2c3d4e5f6",
  "overall_score": 85.5,
  "skill_match_score": 90.0,
  "experience_match_score": 85.0,
  "education_match_score": 80.0,
  "role_similarity_score": 88.0,
  "missing_skills": ["AWS", "Kubernetes"],
  "strengths": "Strong Python and FastAPI experience with 6 years of backend development. Demonstrated expertise in PostgreSQL and Docker. Solid understanding of microservices architecture.",
  "recommendation": "Strong Fit",
  "created_at": "2024-01-13T12:06:00"
}
```

---

#### Get Match Result
```bash
GET /api/v1/matches/{match_id}
X-API-Key: your_api_key_here
```

**Response (200):**
```json
{
  "match": { ... },
  "job_title": "Senior Python Developer",
  "resume_filename": "john_doe_resume.pdf"
}
```

---

#### List Matches for Job (Ranked)
```bash
GET /api/v1/jobs/{job_id}/matches
X-API-Key: your_api_key_here
```

**Response (200):**
```json
{
  "matches": [
    { "overall_score": 92.5, ... },
    { "overall_score": 85.5, ... },
    { "overall_score": 68.0, ... }
  ],
  "total": 3
}
```

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `GROQ_API_KEY` | Groq API key (required) | - |
| `API_KEY` | Application API key (required) | - |
| `UPLOAD_DIR` | Resume storage directory | `./data/uploads` |
| `VECTOR_STORE_DIR` | FAISS index storage | `./data/vector_store` |
| `DATA_DIR` | JSON database directory | `./data/db` |
| `LOG_LEVEL` | Logging level | `INFO` |
| `EMBEDDING_MODEL` | Sentence transformer model | `all-MiniLM-L6-v2` |
| `LLM_MODEL` | Groq model name | `llama-3.1-70b-versatile` |
| `LLM_TEMPERATURE` | LLM temperature | `0.3` |

### Custom Weightage

You can customize scoring weightage per job:
```json
{
  "title": "Data Scientist",
  "weightage": {
    "skills": 0.5,
    "experience": 0.2,
    "education": 0.25,
    "role_similarity": 0.05
  }
}
```

## 🏭 Production Considerations

### Scalability
- **Database**: Replace JSON storage with PostgreSQL/MongoDB
- **File Storage**: Migrate to S3/Azure Blob Storage
- **Vector Store**: Consider Pinecone/Weaviate for distributed setup
- **Caching**: Add Redis for frequently accessed data
- **Queue**: Use Celery for async resume processing

### Security
- **Authentication**: Upgrade to OAuth2/JWT
- **Rate Limiting**: Add request throttling
- **Input Validation**: Already implemented via Pydantic
- **File Scanning**: Add virus scanning for uploads

### Monitoring
- **Logging**: Already structured and production-ready
- **Metrics**: Add Prometheus/Grafana
- **Tracing**: Integrate OpenTelemetry
- **Alerts**: Set up error notifications

### Performance
- **Batch Processing**: Process multiple resumes concurrently
- **Embedding Caching**: Cache embeddings for repeated queries
- **Connection Pooling**: For database connections
- **CDN**: For static assets

## 🧪 Testing

### Manual Testing Workflow

1. **Start the server**
```bash
uvicorn app.main:app --reload --port 8000
```

2. **Create a job**
```bash
curl -X POST http://localhost:8000/api/v1/jobs \
  -H "X-API-Key: your_api_key_here" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Senior Backend Engineer",
    "description": "Looking for experienced backend engineer...",
    "required_skills": ["Python", "FastAPI", "PostgreSQL"],
    "min_experience_years": 5,
    "required_education": "Bachelors in Computer Science"
  }'
```

3. **Upload resumes**
```bash
curl -X POST http://localhost:8000/api/v1/jobs/{job_id}/resumes \
  -H "X-API-Key: your_api_key_here" \
  -F "file=@resume1.pdf"
```

4. **Trigger matching**
```bash
curl -X POST http://localhost:8000/api/v1/jobs/{job_id}/resumes/{resume_id}/match \
  -H "X-API-Key: your_api_key_here"
```

5. **View ranked results**
```bash
curl http://localhost:8000/api/v1/jobs/{job_id}/matches \
  -H "X-API-Key: your_api_key_here"
```

## 🐛 Troubleshooting

### Common Issues

**Issue**: `ModuleNotFoundError: No module named 'app'`
- **Solution**: Ensure you're in the project root and virtual environment is activated

**Issue**: `ValidationError: GROQ_API_KEY field required`
- **Solution**: Set `GROQ_API_KEY` in `.env` file

**Issue**: `Invalid file type`
- **Solution**: Only PDF and DOCX files are supported

**Issue**: `Failed to extract text from PDF`
- **Solution**: Ensure PDF is not encrypted or image-based (OCR not supported)

**Issue**: `LLM generation failed`
- **Solution**: Check Groq API key validity and rate limits. System will still return scores without LLM explanation.

## 📄 License

This project is provided as-is for educational and commercial use.

## 🤝 Contributing

This is a production-ready template. Customize as needed for your specific use case.

## 📞 Support

For issues or questions:
1. Check the troubleshooting section
2. Review API documentation at `/docs`
3. Check application logs in `./logs/app.log`

---

**Built with ❤️ using FastAPI, LangChain, and Groq LLM**
