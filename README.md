# Luganda-English Translator

[![Deployment Status](https://img.shields.io/badge/deployment-live-brightgreen)](YOUR_RENDER_URL)

AI-powered translation service for Luganda to English using Hugging Face models.

## 🚀 Live Demo

**Production URL:** [YOUR_RENDER_URL](YOUR_RENDER_URL)
**API Documentation:** [YOUR_RENDER_URL/docs](YOUR_RENDER_URL/docs)

## 📖 API Usage

### Translation Endpoint

```bash
curl -X POST "YOUR_RENDER_URL/translate" \
  -H "Content-Type: application/json" \
  -d '{"text": "Webale nnyo"}'
```

### Sample Translations

Test the API with these Luganda phrases:

```bash
# "Sir, everything is fine"
curl -X POST "YOUR_RENDER_URL/translate" \
  -H "Content-Type: application/json" \
  -d '{"text": "Ssebo buli kimu kiri bulungi"}' | jq

# "Thank you very much"
curl -X POST "YOUR_RENDER_URL/translate" \
  -H "Content-Type: application/json" \
  -d '{"text": "Webale nnyo"}' | jq

# "Let's go"
curl -X POST "YOUR_RENDER_URL/translate" \
  -H "Content-Type: application/json" \
  -d '{"text": "Tugenda wa"}' | jq

# "How are you?"
curl -X POST "YOUR_RENDER_URL/translate" \
  -H "Content-Type: application/json" \
  -d '{"text": "Osuubira otya"}' | jq

# "This has been very good"
curl -X POST "YOUR_RENDER_URL/translate" \
  -H "Content-Type: application/json" \
  -d '{"text": "Kino kibadde kirungi nnyo"}' | jq
```

## 🏥 Health Check

```bash
curl YOUR_RENDER_URL/health
```

## 🔧 Available Models

```bash
curl YOUR_RENDER_URL/models
```

## 🌟 Features

- FastAPI-based REST API
- Hugging Face transformer models
- Interactive web interface
- Health monitoring
- Model switching capability
- Automatic API documentation

## 📊 Model Information

- **Primary Model:** marlonbino/luganda-translator-models
- **Fallback Model:** Helsinki-NLP/opus-mt-lg-en
- **Framework:** Hugging Face Transformers
- **Task:** Sequence-to-sequence translation

## 🚀 Deployment

Deployed on Render with automatic builds from the `render-deployment` branch.

## 📝 Version

Current version: v1.0-render
