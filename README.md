<p align="center">
  <img src="https://img.shields.io/badge/Voice%20Lens-AI%20Speech%20Processing-1E3A8A?style=for-the-badge" alt="Voice Lens" />
</p>

<h1 align="center">Voice Lens</h1>

<p align="center">
  <strong>Nền tảng xử lý giọng nói theo thời gian thực</strong> với kiến trúc microservices, event-driven, hỗ trợ tiếng Việt và đa ngôn ngữ.
</p>

<p align="center">
  <a href="#tổng-quan-hệ-thống">Tổng quan</a> •
  <a href="#công-nghệ-sử-dụng">Công nghệ</a> •
  <a href="#kiến-trúc-hệ-thống">Kiến trúc</a> •
  <a href="#luồng-hoạt-động">Luồng hoạt động</a> •
  <a href="#quick-start">Quick Start</a> •
  <a href="#hướng-dẫn-cài-đặt-trên-máy-tính">Cài đặt máy tính</a> •
  <a href="#xử-lý-lỗi">Troubleshooting</a>
</p>

---

## Mục lục

- [Tổng quan hệ thống](#tổng-quan-hệ-thống)
- [Tính năng](#tính-năng)
- [Công nghệ sử dụng](#công-nghệ-sử-dụng)
- [Kiến trúc hệ thống](#kiến-trúc-hệ-thống)
- [Luồng hoạt động](#luồng-hoạt-động)
- [Yêu cầu hệ thống](#yêu-cầu-hệ-thống)
- [Quick Start](#quick-start)
- [Hướng dẫn cài đặt trên máy tính](#hướng-dẫn-cài-đặt-trên-máy-tính)
- [Cài đặt chi tiết](#cài-đặt-chi-tiết)
- [Cấu hình môi trường](#cấu-hình-môi-trường)
- [Sử dụng](#sử-dụng)
- [Cấu trúc dự án](#cấu-trúc-dự-án)
- [Xử lý lỗi](#xử-lý-lỗi)
- [License](#license)

---

## Tổng quan hệ thống

**Voice Lens** là nền tảng xử lý giọng nói (speech-to-text) được thiết kế cho cuộc họp, hội nghị và ghi chú tự động. Hệ thống hỗ trợ:

- **Real-time streaming** – Ghi âm và chuyển lời nói thành văn bản theo thời gian thực qua WebSocket
- **Batch processing** – Upload file audio/video (MP3, WAV, MP4, v.v.) và xử lý hàng loạt
- **Speaker diarization** – Phân biệt người nói (Speaker 1, 2, 3...)
- **NLP pipeline** – Trích xuất entities, keywords, sentiment, embeddings
- **AI summarization** – Tóm tắt cuộc họp (GPT-4o, GPT-3.5, hoặc Ollama)
- **Hybrid search** – Tìm kiếm BM25 + Semantic trong transcript đã index
- **Multi-language** – Hỗ trợ tiếng Việt, tiếng Anh và các ngôn ngữ khác

Kiến trúc **microservices** và **event-driven** (Apache Kafka) cho phép mở rộng độc lập từng thành phần và xử lý song song nhiều session.

---

## Tính năng

| Tính năng | Mô tả |
|-----------|-------|
| **Streaming ASR** | Ghi âm trực tiếp → partial transcript trong vài giây (Whisper small) |
| **Batch ASR** | Upload file → transcript hoàn chỉnh (Whisper large-v3) |
| **Diarization** | Pyannote 3.1 – phân biệt người nói |
| **NER** | BERT large NER – trích xuất tên riêng, địa điểm, tổ chức |
| **Keywords** | KeyBERT – từ khóa quan trọng |
| **Sentiment** | RoBERTa – cảm xúc theo đoạn |
| **Embeddings** | all-MiniLM-L6-v2 (384-d) – vector search |
| **BERTopic** | Phát hiện chủ đề |
| **Summary** | Map-reduce với GPT-4o / Ollama fallback |
| **Search** | BM25 + Semantic, RRF fusion |
| **Export** | PDF, DOCX, SRT, VTT, JSON |

---

## Công nghệ sử dụng

### Backend

| Thành phần | Công nghệ |
|------------|-----------|
| **Framework** | FastAPI 0.109+, Uvicorn |
| **Ngôn ngữ** | Python 3.11+ |
| **ORM** | SQLAlchemy 2.0 (async) |
| **Database** | PostgreSQL 16 |
| **Cache / Session** | Redis 7 |
| **Message Queue** | Apache Kafka 7.5, Confluent |
| **Search** | Elasticsearch 8.11 |
| **Object Storage** | MinIO |
| **ASR** | faster-whisper (small streaming, large-v3 batch) |
| **Diarization** | pyannote.audio 3.1 |
| **NLP** | HuggingFace Transformers (BERT, RoBERTa), KeyBERT, BERTopic |
| **Embeddings** | sentence-transformers (all-MiniLM-L6-v2) |
| **Summarization** | LangChain, OpenAI API, Ollama |
| **Auth** | JWT RS256, httpOnly cookie (refresh) |
| **Logging** | structlog |

### Frontend

| Thành phần | Công nghệ |
|------------|-----------|
| **Framework** | React 18 |
| **Build** | Vite 5 |
| **Ngôn ngữ** | TypeScript |
| **Styling** | Tailwind CSS |
| **State** | Zustand |
| **Server State** | TanStack React Query |
| **Charts** | Recharts |
| **Routing** | React Router 6 |
| **Icons** | Lucide React |

### Infrastructure

| Thành phần | Công nghệ |
|------------|-----------|
| **Container** | Docker, Docker Compose |
| **Database** | PostgreSQL 16 Alpine |
| **Search** | Elasticsearch 8.11 |
| **Broker** | Kafka 7.5, Zookeeper |
| **Storage** | MinIO |
| **Monorepo** | Turborepo (npm workspaces) |

---

## Kiến trúc hệ thống

### High-level Architecture

```
                                    ┌─────────────────────────────────────────────────────────────┐
                                    │                        CLIENT LAYER                          │
                                    │  ┌─────────────────────────────────────────────────────┐    │
                                    │  │  Web App (React + Vite + TypeScript)                 │    │
                                    │  │  • Dashboard  • Recording  • Search  • Transcript    │    │
                                    │  └─────────────────────────────────────────────────────┘    │
                                    └───────────────────────────────┬─────────────────────────────┘
                                                                    │ HTTP / WebSocket
                                    ┌───────────────────────────────▼─────────────────────────────┐
                                    │                      API GATEWAY (FastAPI)                   │
                                    │  • JWT Auth (RS256)  • RBAC  • Rate limiting  • Proxy       │
                                    └───────────────────────────────┬─────────────────────────────┘
                                                                    │
            ┌───────────────────────────────────────────────────────┼───────────────────────────────────────────────────────┐
            │                                                       │                                                       │
            ▼                                                       ▼                                                       ▼
┌───────────────────────┐                           ┌───────────────────────┐                           ┌───────────────────────┐
│   INGEST SERVICE      │                           │   SESSIONS API        │                           │   SEARCH PROXY        │
│   • WebSocket stream  │                           │   (PostgreSQL CRUD)   │                           │   → Search Service    │
│   • File upload       │                           │                       │                           │   • Hybrid search     │
│   • VAD, normalize    │                           └───────────────────────┘                           │   • Suggest           │
└───────────┬───────────┘                                                                              └───────────────────────┘
            │
            │ Kafka
            ▼
┌───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                          APACHE KAFKA (Event Bus)                                                          │
│  audio.raw │ transcript.partial │ transcript.complete │ transcript.diarized │ nlp.results │ jobs.upload │ summary.complete  │
└───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┘
            │
            ├──────────────────┬──────────────────┬──────────────────┬──────────────────┬──────────────────┐
            ▼                  ▼                  ▼                  ▼                  ▼                  ▼
┌───────────────┐   ┌───────────────┐   ┌───────────────┐   ┌───────────────┐   ┌───────────────┐   ┌───────────────┐
│  ASR SERVICE  │   │ DIARIZATION   │   │  NLP SERVICE  │   │ SUMMARY SVC   │   │ SEARCH SVC    │   │  PostgreSQL   │
│  Whisper      │   │ pyannote      │   │  NER, KWs,    │   │ GPT-4o        │   │ ES + Vector   │   │  Source of    │
│  streaming    │   │ speaker IDs   │   │  sentiment,   │   │ Ollama        │   │ BM25+Semantic │   │  truth        │
│  batch        │   │               │   │  embeddings   │   │ map-reduce    │   │               │   │               │
└───────────────┘   └───────────────┘   └───────┬───────┘   └───────────────┘   └───────┬───────┘   └───────────────┘
                                                │                                       │
                                                ▼                                       ▼
                                    ┌───────────────────────┐               ┌───────────────────────┐
                                    │   Elasticsearch 8.11  │               │        MinIO          │
                                    │   • Full-text (BM25)  │               │   • voice-lens-audio  │
                                    │   • Vector (kNN)      │               │   • transcripts       │
                                    └───────────────────────┘               └───────────────────────┘
```

### Service Diagram

```
┌────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                                    VOICE LENS MICROSERVICES                                                 │
├─────────────┬───────────┬─────────────┬─────────────┬─────────────┬─────────────┬─────────────┬─────────────┬──────────────┤
│   Service   │   Port    │  Database   │   Kafka     │   MinIO     │   Redis     │    ES       │   Models    │   External   │
├─────────────┼───────────┼─────────────┼─────────────┼─────────────┼─────────────┼─────────────┼─────────────┼──────────────┤
│ api-gateway │ 8000      │ PostgreSQL  │ -           │ -           │ ✓           │ -           │ -           │ -            │
│ ingest      │ 8001      │ PostgreSQL  │ Producer    │ ✓           │ -           │ -           │ Silero VAD  │ -            │
│ asr         │ 8002      │ -           │ Consumer +  │ ✓ (batch)   │ -           │ -           │ Whisper     │ -            │
│             │           │             │ Producer    │             │             │             │ small/large │              │
│ diarization │ 8003      │ -           │ Consumer +  │ ✓           │ -           │ -           │ pyannote    │ HuggingFace  │
│             │           │             │ Producer    │             │             │             │ 3.1         │ Token        │
│ nlp         │ 8004      │ -           │ Consumer +  │ -           │ -           │ Indexer     │ BERT,       │ HuggingFace  │
│             │           │             │ Producer    │             │             │             │ KeyBERT,    │ Token        │
│             │           │             │             │             │             │             │ RoBERTa     │              │
│ summary     │ 8005      │ PostgreSQL  │ Consumer +  │ -           │ -           │ -           │ -           │ OpenAI API   │
│             │           │             │ Producer    │             │             │             │             │ or Ollama    │
│ search      │ 8006      │ -           │ -           │ -           │ -           │ Reader +    │ sentence-   │ -            │
│             │           │             │             │             │             │ Vector      │ transformers│              │
│ web         │ 3000      │ -           │ -           │ -           │ -           │ -           │ -           │ -            │
└─────────────┴───────────┴─────────────┴─────────────┴─────────────┴─────────────┴─────────────┴─────────────┴──────────────┘
```

---

## Luồng hoạt động

### 1. Luồng Streaming (Real-time)

```
User bật ghi âm
       │
       ▼
┌──────────────────┐    WebSocket     ┌──────────────────┐    PCM chunks    ┌──────────────────┐
│  Web App         │ ───────────────▶ │  Ingest Service  │ ───────────────▶ │  Kafka           │
│  useAudioCapture │  (token, audio)  │  VAD, normalize  │  audio.raw       │  audio.raw       │
└──────────────────┘                  └──────────────────┘                  └────────┬─────────┘
                                                                                     │
                                                                                     ▼
                                                                            ┌──────────────────┐
                                                                            │  ASR Service     │
                                                                            │  Whisper small   │
                                                                            │  transcribe      │
                                                                            └────────┬─────────┘
                                                                                     │
                                                                                     │ transcript.partial
                                                                                     ▼
                                                                            ┌──────────────────┐
                                                                            │  Client (WS)     │
                                                                            │  hiển thị partial│
                                                                            └──────────────────┘
```

### 2. Luồng Upload + Batch

```
User upload file (WAV/MP3/MP4)
       │
       ▼
┌──────────────────┐    HTTP POST     ┌──────────────────┐    jobs.upload   ┌──────────────────┐
│  API Gateway     │ ───────────────▶ │  Ingest Service  │ ───────────────▶ │  Kafka           │
│  /api/ingest/    │                  │  ffmpeg, MinIO   │                  │  jobs.upload     │
│  upload          │                  └──────────────────┘                  └────────┬─────────┘
└──────────────────┘                                                                    │
                                                                                        ▼
                                                                               ┌──────────────────┐
                                                                               │  ASR Service     │
                                                                               │  Download MinIO  │
                                                                               │  Whisper large   │
                                                                               └────────┬─────────┘
                                                                                        │
                                                                                        │ transcript.complete
                                                                                        ▼
                                                                               ┌──────────────────┐
                                                                               │  Diarization     │
                                                                               │  pyannote        │
                                                                               └────────┬─────────┘
                                                                                        │
                                                                                        │ transcript.diarized
                                                                                        ▼
                                                                               ┌──────────────────┐
                                                                               │  NLP Service     │
                                                                               │  NER, KWs,       │
                                                                               │  sentiment, embed │
                                                                               └────────┬─────────┘
                                                                                        │
                                                                                        │ nlp.results
                                                                                        ▼
                              ┌────────────────────────────────────────────────────────┴─────────────┐
                              │                                                                      │
                              ▼                                                                      ▼
                     ┌──────────────────┐                                                  ┌──────────────────┐
                     │  Summary Service │                                                  │  Elasticsearch   │
                     │  consume nlp     │                                                  │  index segments  │
                     │  GPT summarize   │                                                  └──────────────────┘
                     └──────────────────┘                                                           │
                              │                                                                      │
                              │ summary.complete                                                    │
                              ▼                                                                      ▼
                     ┌──────────────────┐                                                  ┌──────────────────┐
                     │  PostgreSQL      │                                                  │  Search Service  │
                     │  update session  │                                                  │  hybrid search   │
                     └──────────────────┘                                                  └──────────────────┘
```

### 3. Kafka Topics Flow

```
audio.raw          ← Ingest (streaming chunks)
jobs.upload        ← Ingest (upload jobs)
       │
       ▼
transcript.partial ← ASR (streaming)
transcript.complete← ASR (batch)
       │
       ▼
transcript.diarized← Diarization
       │
       ▼
nlp.results        ← NLP
       │
       ├──────────────────────────────┐
       ▼                              ▼
summary.complete   ← Summary     Elasticsearch ← NLP (index)
```

---

## Yêu cầu hệ thống

| Thành phần | Tối thiểu | Khuyến nghị |
|------------|-----------|-------------|
| **Docker** | 20.10+ | Mới nhất |
| **Docker Compose** | 2.0+ | 2.x |
| **RAM** | 16 GB | 32 GB |
| **CPU** | 4 cores | 8+ cores |
| **Ổ cứng** | 20 GB | 50 GB+ |
| **GPU** | Không bắt buộc | NVIDIA (CUDA) cho ASR & Diarization |

---

## Quick Start

```bash
# 1. Clone
git clone <repository-url>
cd voice-lens

# 2. Environment
cp .env.example .env

# 3. JWT keys (required)
mkdir -p keys
openssl genrsa -out keys/private.pem 2048
openssl rsa -in keys/private.pem -pubout -out keys/public.pem

# 4. Add to .env:
# JWT_PRIVATE_KEY = content of keys/private.pem
# JWT_PUBLIC_KEY  = content of keys/public.pem

# 5. Run
docker-compose up -d

# 6. Wait 3-5 min, then:
# Web:    http://localhost:3000
# API:    http://localhost:8000/docs
# MinIO:  http://localhost:9001
```

**Đăng ký tài khoản:**
```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@voicelens.dev","password":"Admin123!","full_name":"Admin","workspace_name":"My Workspace"}'
```

---

## Hướng dẫn cài đặt trên máy tính

Hướng dẫn từng bước cài đặt Voice Lens trên Windows, macOS và Linux.

### 1. Yêu cầu trước khi cài

| Yêu cầu | Chi tiết |
|---------|----------|
| Hệ điều hành | Windows 10/11, macOS 10.15+, Ubuntu 20.04+ |
| RAM | Tối thiểu 16 GB |
| Ổ cứng | Ít nhất 20 GB trống |
| Kết nối | Internet để tải Docker images và models |
| Quyền | Quyền Administrator (Windows) hoặc sudo (Linux) |

---

### 2. Cài đặt Docker

#### 2.1 Windows

1. **Tải Docker Desktop**
   - Truy cập: https://www.docker.com/products/docker-desktop/
   - Chọn **Download for Windows**

2. **Cài đặt**
   - Chạy file `Docker Desktop Installer.exe`
   - Bật **Use WSL 2 instead of Hyper-V** (nếu được hỏi)
   - Nhấn **OK** và đợi cài đặt xong
   - Khởi động lại máy nếu được yêu cầu

3. **Khởi động Docker**
   - Mở **Docker Desktop** từ Start Menu
   - Đợi biểu tượng Docker ở system tray chuyển sang trạng thái "Running"
   - Mở **PowerShell** hoặc **Command Prompt**, chạy:
     ```powershell
     docker --version
     docker-compose --version
     ```

4. **Nếu chưa có Git**
   - Tải: https://git-scm.com/download/win
   - Cài đặt với tùy chọn mặc định (bao gồm Git Bash và OpenSSL)

#### 2.2 macOS

1. **Cách 1: Homebrew (khuyến nghị)**
   ```bash
   brew install --cask docker
   ```

2. **Cách 2: Tải trực tiếp**
   - Truy cập: https://www.docker.com/products/docker-desktop/
   - Chọn **Download for Mac** (Apple Silicon hoặc Intel)
   - Mở file `.dmg`, kéo Docker vào Applications
   - Mở Docker từ Applications và chấp nhận điều khoản

3. **Kiểm tra**
   ```bash
   docker --version
   docker-compose --version
   ```

#### 2.3 Ubuntu / Debian

```bash
# Cập nhật hệ thống
sudo apt update && sudo apt upgrade -y

# Cài Docker
sudo apt install -y docker.io docker-compose

# Thêm user vào group docker (tránh phải dùng sudo)
sudo usermod -aG docker $USER

# Đăng xuất và đăng nhập lại, hoặc chạy:
newgrp docker

# Kiểm tra
docker --version
docker-compose --version
docker run hello-world
```

---

### 3. Tải mã nguồn Voice Lens

```bash
# Clone repository (thay <repository-url> bằng URL thực tế)
git clone <repository-url>
cd voice-lens
```

**Trên Windows (nếu dùng Command Prompt):**
```cmd
git clone <repository-url>
cd voice-lens
```

---

### 4. Cấu hình môi trường

#### 4.1 Sao chép file cấu hình

```bash
cp .env.example .env
```

**Windows (Command Prompt):**
```cmd
copy .env.example .env
```

#### 4.2 Tạo khóa JWT

Khóa JWT dùng để xác thực API. Bắt buộc phải có.

**Linux / macOS / Git Bash (Windows):**
```bash
mkdir -p keys
openssl genrsa -out keys/private.pem 2048
openssl rsa -in keys/private.pem -pubout -out keys/public.pem
```

**Windows (PowerShell):**
```powershell
New-Item -ItemType Directory -Force -Path keys
openssl genrsa -out keys\private.pem 2048
openssl rsa -in keys\private.pem -pubout -out keys\public.pem
```

> Nếu báo lỗi "openssl không được nhận dạng", cài [Git for Windows](https://git-scm.com/download/win) (đi kèm OpenSSL) và chạy lệnh trong **Git Bash**.

#### 4.3 Thêm khóa vào file .env

1. Mở file `keys/private.pem` bằng Notepad hoặc editor bất kỳ
2. Copy **toàn bộ** nội dung (kể cả dòng `-----BEGIN RSA PRIVATE KEY-----` và `-----END RSA PRIVATE KEY-----`)
3. Mở file `.env`
4. Tìm hoặc thêm dòng `JWT_PRIVATE_KEY=`
5. Dán nội dung vào, đặt trong dấu ngoặc kép:
   ```
   JWT_PRIVATE_KEY="-----BEGIN RSA PRIVATE KEY-----
   MIIE... (nội dung)
   -----END RSA PRIVATE KEY-----"
   ```
6. Làm tương tự với `keys/public.pem` cho `JWT_PUBLIC_KEY=`

**Hoặc dùng lệnh (Linux/macOS/Git Bash) – thêm 2 dòng vào cuối .env:**
```bash
printf '\nJWT_PRIVATE_KEY="%s"\n' "$(cat keys/private.pem)" >> .env
printf 'JWT_PUBLIC_KEY="%s"\n' "$(cat keys/public.pem)" >> .env
```
> Lưu ý: Một số hệ thống yêu cầu JWT trên một dòng. Nếu gặp lỗi, thêm thủ công như hướng dẫn trên.

---

### 5. Chạy không GPU (máy không có card NVIDIA)

Nếu máy **không có** GPU NVIDIA, cần tắt yêu cầu GPU để ASR và Diarization chạy trên CPU.

1. Mở file `docker-compose.yml`
2. Tìm section `voice-lens-asr` (khoảng dòng 240)
3. Tìm block:
   ```yaml
   deploy:
     resources:
       reservations:
         devices:
           - driver: nvidia
             count: 1
             capabilities: [gpu]
   ```
4. Thêm `#` trước mỗi dòng để comment, hoặc xóa toàn bộ block
5. Làm tương tự với `voice-lens-diarization` (khoảng dòng 265)

---

### 6. Khởi động hệ thống

```bash
docker-compose up -d
```

Lần đầu chạy sẽ mất **3–7 phút** do tải Docker images và model Whisper.

Theo dõi log:
```bash
docker-compose logs -f
```
Thoát: nhấn `Ctrl+C`

Kiểm tra trạng thái:
```bash
docker-compose ps
```
Tất cả services phải ở trạng thái `Up`.

---

### 7. Tạo tài khoản đầu tiên

Sau khi các service đã chạy (đợi thêm 1–2 phút để API Gateway sẵn sàng):

**Linux / macOS / Git Bash:**
```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@voicelens.dev","password":"Admin123!","full_name":"Administrator","workspace_name":"My Workspace"}'
```

**Windows (PowerShell):**
```powershell
Invoke-RestMethod -Uri "http://localhost:8000/auth/register" `
  -Method Post `
  -ContentType "application/json" `
  -Body '{"email":"admin@voicelens.dev","password":"Admin123!","full_name":"Administrator","workspace_name":"My Workspace"}'
```

Nếu thành công, response sẽ chứa thông tin user. Dùng email và password để đăng nhập trên web.

---

### 8. Truy cập ứng dụng

| Ứng dụng | URL | Ghi chú |
|----------|-----|---------|
| **Web** | http://localhost:3000 | Giao diện chính |
| **API Docs** | http://localhost:8000/docs | Swagger UI |
| **MinIO Console** | http://localhost:9001 | Đăng nhập: minioadmin / minioadmin123 |

Mở trình duyệt, truy cập http://localhost:3000, đăng nhập bằng tài khoản vừa tạo.

---

### 9. Dừng hệ thống

```bash
docker-compose down
```

Để xóa cả dữ liệu (database, file đã upload):
```bash
docker-compose down -v
```

---

### 10. Khởi động lại sau khi tắt máy

```bash
cd voice-lens
docker-compose up -d
```

Dữ liệu được lưu trong Docker volumes nên vẫn giữ nguyên sau khi tắt máy (trừ khi chạy `docker-compose down -v`).

---

## Cài đặt chi tiết

### Bước 1: Cài Docker

- **Windows:** [Docker Desktop](https://www.docker.com/products/docker-desktop/) (WSL 2)
- **macOS:** `brew install --cask docker` hoặc Docker Desktop
- **Ubuntu:** `sudo apt install docker.io docker-compose && sudo usermod -aG docker $USER`

### Bước 2: Clone và cấu hình

```bash
git clone <repository-url>
cd voice-lens
cp .env.example .env
```

### Bước 3: Tạo JWT keys

```bash
mkdir -p keys
openssl genrsa -out keys/private.pem 2048
openssl rsa -in keys/private.pem -pubout -out keys/public.pem
```

Mở `.env`, thêm `JWT_PRIVATE_KEY` và `JWT_PUBLIC_KEY` (copy toàn bộ nội dung từ `keys/private.pem` và `keys/public.pem`).

### Bước 4: Chạy không GPU (nếu không có NVIDIA)

Sửa `docker-compose.yml`, comment block `deploy.resources` trong `voice-lens-asr` và `voice-lens-diarization`:

```yaml
# deploy:
#   resources:
#     reservations:
#       devices:
#         - driver: nvidia
#           count: 1
#           capabilities: [gpu]
```

### Bước 5: Khởi động

```bash
docker-compose up -d
docker-compose logs -f   # theo dõi log
```

---

## Cấu hình môi trường

| Biến | Mô tả | Mặc định |
|------|-------|----------|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql+asyncpg://voicelens:voicelens_dev@postgres:5432/voice_lens` |
| `REDIS_URL` | Redis URL | `redis://redis:6379` |
| `KAFKA_BOOTSTRAP_SERVERS` | Kafka brokers | `kafka:29092` |
| `ELASTICSEARCH_URL` | Elasticsearch URL | `http://elasticsearch:9200` |
| `MINIO_ENDPOINT` | MinIO endpoint | `minio:9000` |
| `MINIO_ACCESS_KEY` | MinIO access key | `minioadmin` |
| `MINIO_SECRET_KEY` | MinIO secret key | `minioadmin123` |
| `JWT_PRIVATE_KEY` | RSA private key (PEM) | **Bắt buộc** |
| `JWT_PUBLIC_KEY` | RSA public key (PEM) | **Bắt buộc** |
| `OPENAI_API_KEY` | OpenAI API key | Cho Summary (tùy chọn, fallback Ollama) |
| `HUGGINGFACE_TOKEN` | HuggingFace token | Cho Diarization (pyannote) |
| `VITE_API_URL` | API base URL (frontend) | `http://localhost:8000` |
| `VITE_WS_URL` | WebSocket URL (frontend) | `ws://localhost:8001` |

---

## Sử dụng

### Lệnh Docker

```bash
docker-compose up -d              # Chạy nền
docker-compose up                 # Chạy + xem log
docker-compose logs -f <service>  # Log một service
docker-compose down               # Dừng
docker-compose down -v            # Dừng + xóa volumes
```

### Health check

```bash
curl http://localhost:8000/health
curl http://localhost:8001/health
```

### API docs

- Swagger: http://localhost:8000/docs  
- ReDoc:   http://localhost:8000/redoc

---

## Cấu trúc dự án

```
voice-lens/
├── apps/
│   ├── api-gateway/          # Cổng API, Auth, proxy
│   ├── ingest-service/       # Upload, WebSocket stream
│   ├── asr-service/          # Whisper ASR
│   ├── diarization-service/  # pyannote diarization
│   ├── nlp-service/          # NER, keywords, sentiment, embeddings
│   ├── summary-service/      # LLM summarization
│   ├── search-service/       # Hybrid search (BM25 + Semantic)
│   └── web/                  # React frontend
├── packages/
│   ├── shared-types/         # TypeScript types
│   └── kafka-schemas/        # Event schemas (Pydantic)
├── infra/
│   └── docker/               # PostgreSQL init, Kafka topics
├── tests/
├── keys/                     # JWT keys (gitignore)
├── docker-compose.yml
├── .env.example
└── README.md
```

---

## Xử lý lỗi

| Vấn đề | Cách xử lý |
|--------|------------|
| **401 Unauthorized** | Kiểm tra JWT keys trong `.env`, restart api-gateway và ingest |
| **Kafka topic not found** | `docker-compose up kafka-init` |
| **MinIO bucket missing** | `docker-compose up minio-init` |
| **Elasticsearch connection refused** | Đợi ES khởi động (~2 phút) |
| **ASR/Diarization crash** | Tắt GPU trong docker-compose (xem Bước 4 ở Cài đặt) |
| **Port already in use** | `netstat -ano \| findstr :8000` (Windows) hoặc `lsof -i :8000` (Linux/macOS) |

---

## License

Proprietary
