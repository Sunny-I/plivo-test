# AI Agents Platform

A Django-based platform with three AI agents for conversation analysis, image analysis, and document summarization.

## Features

- **Conversation Agent**: Audio transcription using OpenAI Whisper + conversation summarization using GEMINI
- **Image Agent**: Image analysis and description using GEMINI Pro Vision
- **Document Agent**: Document summarization using GEMINI Pro (supports PDF, DOCX, and URLs)

## Setup Instructions

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Environment Configuration

Copy the environment template and update with your API keys:

```bash
cp .env.production .env
```

Edit `.env` file with your actual API keys:
- `OPENAI_API_KEY`: For audio transcription (Whisper API)
- `GEMINI_API_KEY`: For text generation and image analysis

### 3. Database Setup

```bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
```

### 4. Run the Application

```bash
python manage.py runserver
```

## API Configuration

The platform uses dual API integration:
- **OpenAI API**: Used only for audio transcription (Whisper)
- **GEMINI API**: Used for all text generation and image analysis

## Production Deployment

For production deployment:

1. Set `DEBUG=False` in your `.env` file
2. Update `ALLOWED_HOSTS` with your domain
3. Generate a secure `SECRET_KEY`
4. Consider using PostgreSQL instead of SQLite
5. Set up proper static file serving
6. Enable HTTPS and security headers

## File Structure

```
ai_agents_platform/
├── authentication/          # User authentication
├── conversation_agent/      # Audio analysis agent
├── image_agent/            # Image analysis agent
├── document_agent/         # Document summarization agent
├── templates/              # HTML templates
├── static/                 # Static files
├── requirements.txt        # Python dependencies
├── .env                   # Environment variables
└── manage.py              # Django management script
```

## Security Notes

- Never commit API keys to version control
- Use environment variables for sensitive configuration
- Enable HTTPS in production
- Regularly update dependencies
- Monitor API usage and costs

## Troubleshooting

1. **Import Errors**: Ensure all dependencies are installed via `pip install -r requirements.txt`
2. **API Errors**: Verify your API keys are correct and have sufficient quota
3. **File Upload Issues**: Check file size limits and supported formats
4. **Database Issues**: Run migrations with `python manage.py migrate`

## Support

For issues or questions, check the Django documentation and API provider documentation.
