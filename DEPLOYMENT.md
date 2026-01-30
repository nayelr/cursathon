# Deployment Guide

This guide covers deploying the AI Concierge Service to various cloud platforms.

## 🚀 Quick Deploy Options

### Option 1: Railway (Recommended for Hackathon)
**Time:** 5 minutes | **Cost:** Free tier available | **Best for:** Quick demos

1. **Install Railway CLI**
```bash
npm i -g @railway/cli
```

2. **Login and Initialize**
```bash
railway login
railway init
```

3. **Add Environment Variables**
```bash
railway variables set OPENAI_API_KEY=your-key
railway variables set YELP_API_KEY=your-key
railway variables set DATABASE_URL=postgresql://...
```

4. **Deploy**
```bash
railway up
```

Your API will be live at `https://your-app.railway.app`

### Option 2: Vercel
**Time:** 5 minutes | **Cost:** Free tier | **Best for:** Fast deployment

1. **Install Vercel CLI**
```bash
npm i -g vercel
```

2. **Create `vercel.json`** (already provided)

3. **Deploy**
```bash
vercel
```

4. **Set Environment Variables**
```bash
vercel env add OPENAI_API_KEY
vercel env add YELP_API_KEY
# ... add other variables
```

5. **Deploy to Production**
```bash
vercel --prod
```

### Option 3: Heroku
**Time:** 10 minutes | **Cost:** Free tier (limited) | **Best for:** Traditional deployment

1. **Install Heroku CLI**
```bash
brew install heroku/brew/heroku  # Mac
# or download from heroku.com
```

2. **Create App**
```bash
heroku create ai-concierge-service
```

3. **Add Buildpack**
```bash
heroku buildpacks:set heroku/python
```

4. **Set Environment Variables**
```bash
heroku config:set OPENAI_API_KEY=your-key
heroku config:set YELP_API_KEY=your-key
```

5. **Create Procfile** (already provided)

6. **Deploy**
```bash
git push heroku main
```

### Option 4: Render
**Time:** 10 minutes | **Cost:** Free tier | **Best for:** Simple setup

1. Go to https://render.com
2. Click "New +" → "Web Service"
3. Connect your GitHub repo
4. Configure:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
5. Add environment variables in dashboard
6. Click "Create Web Service"

## 📦 Docker Deployment

### Create Dockerfile
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Build and Run
```bash
# Build image
docker build -t ai-concierge .

# Run container
docker run -p 8000:8000 \
  -e OPENAI_API_KEY=your-key \
  -e YELP_API_KEY=your-key \
  ai-concierge
```

### Docker Compose
```yaml
version: '3.8'

services:
  api:
    build: .
    ports:
      - "8000:8000"
    env_file:
      - .env
    depends_on:
      - db
      - redis
  
  db:
    image: postgres:15
    environment:
      POSTGRES_DB: concierge_db
      POSTGRES_USER: user
      POSTGRES_PASSWORD: password
    volumes:
      - postgres_data:/var/lib/postgresql/data
  
  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

volumes:
  postgres_data:
```

Run with:
```bash
docker-compose up -d
```

## 🗄️ Database Setup

### PostgreSQL (Production)

1. **Get Database URL**

Railway:
```bash
railway add postgresql
railway variables  # Copy DATABASE_URL
```

Heroku:
```bash
heroku addons:create heroku-postgresql:mini
```

Render:
- Add PostgreSQL in dashboard
- Copy connection string

2. **Update .env**
```env
DATABASE_URL=postgresql+asyncpg://user:pass@host:5432/db
```

3. **Run Migrations** (when implemented)
```bash
alembic upgrade head
```

### Supabase (Alternative)

1. Create project at https://supabase.com
2. Get connection string from Settings → Database
3. Update DATABASE_URL in environment variables

## 📡 Environment Variables Checklist

### Required
```env
# AI Service (at least one)
OPENAI_API_KEY=sk-...
# OR
ANTHROPIC_API_KEY=sk-ant-...

# Restaurant APIs (at least one)
YELP_API_KEY=...
# OR
GOOGLE_PLACES_API_KEY=...

# Security
JWT_SECRET_KEY=your-secure-random-key-change-this
```

### Optional
```env
# Communication
TWILIO_ACCOUNT_SID=...
TWILIO_AUTH_TOKEN=...
TWILIO_PHONE_NUMBER=...

# Database (if not using in-memory)
DATABASE_URL=postgresql+asyncpg://...

# Redis (for caching)
REDIS_URL=redis://...

# Vector Database
PINECONE_API_KEY=...
```

## 🔧 Production Configuration

### Update config for production
```python
# app/core/config.py
class Settings(BaseSettings):
    ENVIRONMENT: str = "production"
    DEBUG: bool = False
    API_BASE_URL: str = "https://your-domain.com"
    
    # ... rest of config
```

### Enable CORS for your frontend
```python
# app/main.py
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://your-frontend.vercel.app",
        "http://localhost:3000"  # for development
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## 🔐 Security Checklist

- [ ] Change JWT_SECRET_KEY to strong random value
- [ ] Set DEBUG=False in production
- [ ] Configure CORS with specific origins
- [ ] Use HTTPS only
- [ ] Add rate limiting
- [ ] Validate all user inputs
- [ ] Use environment variables for secrets
- [ ] Enable PostgreSQL SSL
- [ ] Add API key authentication for sensitive endpoints
- [ ] Set up monitoring and alerts

## 📊 Monitoring Setup

### Sentry (Error Tracking)

1. **Install**
```bash
pip install sentry-sdk
```

2. **Configure**
```python
# app/main.py
import sentry_sdk

sentry_sdk.init(
    dsn="your-sentry-dsn",
    environment=settings.ENVIRONMENT,
    traces_sample_rate=1.0,
)
```

### Logging

```python
# Production logging setup
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler()
    ]
)
```

## 🚦 Health Checks

The `/health` endpoint is ready for:
- Kubernetes liveness probes
- Load balancer health checks
- Monitoring services

```yaml
# Kubernetes example
livenessProbe:
  httpGet:
    path: /health
    port: 8000
  initialDelaySeconds: 30
  periodSeconds: 10
```

## 🔄 CI/CD Setup

### GitHub Actions

Create `.github/workflows/deploy.yml`:
```yaml
name: Deploy

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Deploy to Railway
        env:
          RAILWAY_TOKEN: ${{ secrets.RAILWAY_TOKEN }}
        run: |
          npm i -g @railway/cli
          railway up
```

## 📈 Scaling Considerations

### Horizontal Scaling
- Deploy multiple instances behind load balancer
- Use Redis for shared session storage
- Use PostgreSQL connection pooling

### Vertical Scaling
- Start with 512MB RAM
- Scale to 1GB+ for production
- Monitor CPU and memory usage

### Caching Strategy
```python
# Add Redis caching for restaurant searches
import redis
from functools import lru_cache

redis_client = redis.from_url(settings.REDIS_URL)

@lru_cache(maxsize=100)
async def get_cached_restaurants(query: str):
    # Cache restaurant searches
    pass
```

## 🎯 Performance Optimization

1. **Enable gzip compression**
```python
from fastapi.middleware.gzip import GZipMiddleware
app.add_middleware(GZipMiddleware, minimum_size=1000)
```

2. **Add response caching**
```python
from fastapi_cache import FastAPICache
from fastapi_cache.backends.redis import RedisBackend

@app.on_event("startup")
async def startup():
    redis = aioredis.from_url(settings.REDIS_URL)
    FastAPICache.init(RedisBackend(redis), prefix="fastapi-cache")
```

3. **Database connection pooling**
```python
# Already configured in SQLAlchemy
engine = create_async_engine(
    DATABASE_URL,
    pool_size=10,
    max_overflow=20
)
```

## 🌐 Custom Domain Setup

### Railway
```bash
railway domain
# Follow prompts to add custom domain
```

### Vercel
```bash
vercel domains add your-domain.com
```

### Configure DNS
```
Type: CNAME
Name: api (or @)
Value: your-app.provider.app
```

## 📱 API Gateway (Optional)

For production, consider adding Kong or AWS API Gateway for:
- Rate limiting
- Authentication
- Analytics
- Load balancing

## 🎉 Post-Deployment Checklist

- [ ] API is accessible at production URL
- [ ] All environment variables set correctly
- [ ] Database migrations ran successfully
- [ ] Health check endpoint returns 200
- [ ] API documentation accessible at /docs
- [ ] CORS configured for frontend
- [ ] SSL/HTTPS enabled
- [ ] Monitoring and logging set up
- [ ] Error tracking configured
- [ ] Backup strategy in place
- [ ] Frontend connected and working

## 🆘 Troubleshooting

### Issue: "Module not found" errors
**Solution:** Ensure all dependencies in requirements.txt are installed

### Issue: "Connection refused" to database
**Solution:** Check DATABASE_URL format and network access

### Issue: "API key invalid" errors
**Solution:** Verify environment variables are set correctly

### Issue: Slow response times
**Solution:** Enable caching, check database queries, scale resources

### Issue: "502 Bad Gateway"
**Solution:** Check application is starting correctly, view logs

## 📞 Support Resources

- **Railway Docs:** https://docs.railway.app
- **Vercel Docs:** https://vercel.com/docs
- **FastAPI Deployment:** https://fastapi.tiangolo.com/deployment/
- **PostgreSQL on Cloud:** https://www.postgresql.org/docs/

---

Need help? Check logs first:
```bash
railway logs          # Railway
vercel logs           # Vercel
heroku logs --tail    # Heroku
```
