# AI Story Teller - Backend (Python/FastAPI)

A modern FastAPI backend for the AI Story Teller application, featuring RAG (Retrieval-Augmented Generation) for enhanced story generation, audio transcription and analysis, and comprehensive educational feedback.

## 🚀 Features

- **🤖 AI-Powered Story Generation**: OpenAI GPT integration with RAG enhancement using ChromaDB
- **🎙️ Audio Processing**: AssemblyAI transcription with intelligent scoring and feedback
- **📚 RAG Implementation**: Semantic search and context-aware story generation
- **🔐 JWT Authentication**: Secure cookie-based authentication
- **📊 MongoDB Integration**: Async ODM with Beanie
- **☁️ AWS S3 Storage**: Audio file storage and management
- **🎨 Cloudinary Integration**: Image generation and hosting
- **✅ Comprehensive Testing**: Unit and integration tests with pytest

## 🛠️ Tech Stack

- **Framework**: FastAPI
- **Database**: MongoDB with Beanie ODM
- **Vector Store**: ChromaDB
- **AI Services**: 
  - OpenAI (GPT-3.5/4 for story generation)
  - AssemblyAI (audio transcription)
  - Cloudinary (image generation)
- **Storage**: AWS S3
- **Authentication**: JWT with python-jose
- **Testing**: pytest, pytest-asyncio, httpx
- **LangChain**: For RAG implementation

## 📋 Prerequisites

- Python 3.10+
- MongoDB
- OpenAI API key
- AssemblyAI API key
- AWS account (S3)
- Cloudinary account

## 🔧 Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd ai-story-teller-backend-python
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set up environment variables**

Create a `.env` file in the root directory:

```env
# MongoDB
MONGODB_URI=mongodb://localhost:27017
DATABASE_NAME=ai_story_teller

# JWT
JWT_SECRET=your-secret-key-here
JWT_ALGORITHM=HS256
JWT_EXPIRATION_DAYS=7

# OpenAI
OPENAI_API_KEY=sk-your-openai-key

# Cloudinary
CLOUDINARY_CLOUD_NAME=your-cloud-name
CLOUDINARY_API_KEY=your-api-key
CLOUDINARY_API_SECRET=your-api-secret

# AssemblyAI
ASSEMBLY_AI_API_KEY=your-assemblyai-key

# AWS S3
AWS_ACCESS_KEY_ID=your-access-key
AWS_SECRET_ACCESS_KEY=your-secret-key
AWS_REGION=us-east-1
S3_BUCKET_NAME=your-bucket-name

# Application
FRONTEND_URL=http://localhost:5173
BACKEND_URL=http://localhost:8000
LOG_LEVEL=INFO
CHROMA_DB_PATH=./chroma_db
```

## 🚀 Running the Application

### Development Mode
```bash
uvicorn app.main:app --reload --port 8000
```

The API will be available at `http://localhost:8000`

### API Documentation
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## 🧪 Testing

Run all tests:
```bash
pytest
```

Run with coverage:
```bash
pytest --cov=app --cov-report=html
```

Run specific test file:
```bash
pytest tests/test_auth.py
```

## 📁 Project Structure

```
ai-story-teller-backend-python/
├── app/
│   ├── main.py                 # FastAPI application entry point
│   ├── config.py               # Configuration and settings
│   ├── database.py             # MongoDB connection
│   ├── models/                 # Pydantic models (request/response)
│   │   ├── user.py
│   │   ├── story.py
│   │   ├── assignment.py
│   │   ├── feedback.py
│   │   └── audio.py
│   ├── schemas/                # Beanie document schemas
│   │   ├── user.py
│   │   ├── story.py
│   │   ├── assignment.py
│   │   ├── feedback.py
│   │   └── audio.py
│   ├── routers/                # API route handlers
│   │   ├── users.py
│   │   ├── stories.py
│   │   └── audio.py
│   ├── services/               # Business logic
│   │   ├── user_service.py
│   │   ├── story_service.py
│   │   ├── audio_service.py
│   │   └── rag_service.py
│   ├── openai_client/          # OpenAI integrations
│   │   ├── story_generator.py
│   │   ├── image_generator.py
│   │   ├── question_generator.py
│   │   └── feedback_generator.py
│   ├── middleware/             # Custom middleware
│   │   └── auth.py
│   ├── utils/                  # Utility functions
│   │   ├── jwt.py
│   │   ├── logger.py
│   │   └── s3_client.py
│   └── exceptions.py           # Custom exceptions
├── tests/                      # Test suite
│   ├── conftest.py
│   ├── test_auth.py
│   ├── test_stories.py
│   ├── test_audio.py
│   └── test_rag.py
├── chroma_db/                  # ChromaDB vector store
├── logs/                       # Application logs
├── requirements.txt
└── README.md
```

## 🔌 API Endpoints

### Authentication
- `POST /api/user/signup` - User registration
- `POST /api/user/login` - User login
- `POST /api/user/logout` - User logout
- `GET /api/user/me` - Get current user

### Stories
- `POST /api/story/create` - Create new story (AI-generated)
- `GET /api/story/getStory/{sid}` - Get story by ID
- `GET /api/story/stories/{uid}` - Get all stories for user
- `GET /api/story/getFullStory/{sid}` - Get complete story
- `GET /api/story/getQuestions/{sid}` - Get assignment questions
- `POST /api/story/feedback/{sid}` - Submit assignment answers
- `GET /api/story/getFeedback/{sid}` - Get feedback results

### Audio
- `POST /upload/{sid}` - Upload audio recording
- `POST /process-audio/{aid}` - Process audio (transcribe & score)
- `GET /audio/finalFeedback/{aid}` - Get audio feedback

## 🎯 Key Features Explained

### RAG (Retrieval-Augmented Generation)
The backend uses ChromaDB to store and retrieve similar stories, enhancing the AI's ability to generate contextually relevant and age-appropriate content.

### Audio Analysis
- **Transcription**: AssemblyAI converts speech to text
- **Enhancement**: OpenAI corrects transcription errors using story context
- **Scoring**: Word Error Rate (WER) calculation with weighted scoring
- **Punctuation Analysis**: Identifies punctuation differences
- **Difference Highlighting**: Visual HTML highlighting of reading errors

### Authentication Flow
- JWT tokens stored in HTTP-only cookies
- Automatic token refresh
- Protected routes with dependency injection

## 🔒 Security Features

- HTTP-only cookies for JWT storage
- CORS configuration
- Password hashing with bcrypt
- Input validation with Pydantic
- Environment variable protection

## 📝 Environment Variables Reference

| Variable | Description | Required |
|----------|-------------|----------|
| `MONGODB_URI` | MongoDB connection string | Yes |
| `DATABASE_NAME` | Database name | Yes |
| `JWT_SECRET` | Secret key for JWT signing | Yes |
| `OPENAI_API_KEY` | OpenAI API key | Yes |
| `ASSEMBLY_AI_API_KEY` | AssemblyAI API key | Yes |
| `AWS_ACCESS_KEY_ID` | AWS access key | Yes |
| `AWS_SECRET_ACCESS_KEY` | AWS secret key | Yes |
| `S3_BUCKET_NAME` | S3 bucket name | Yes |
| `CLOUDINARY_CLOUD_NAME` | Cloudinary cloud name | Yes |
| `CLOUDINARY_API_KEY` | Cloudinary API key | Yes |
| `CLOUDINARY_API_SECRET` | Cloudinary API secret | Yes |
| `FRONTEND_URL` | Frontend URL for CORS | Yes |
| `LOG_LEVEL` | Logging level (INFO/DEBUG/ERROR) | No |
| `CHROMA_DB_PATH` | ChromaDB storage path | No |

## 🐛 Troubleshooting

### MongoDB Connection Issues
```bash
# Check if MongoDB is running
sudo systemctl status mongod

# Start MongoDB
sudo systemctl start mongod
```

### ChromaDB Initialization Errors
```bash
# Clear ChromaDB directory
rm -rf chroma_db/
```

### Import Errors
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

## 📄 License

MIT License - see LICENSE file for details

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📧 Contact

For questions or support, please open an issue on GitHub.
