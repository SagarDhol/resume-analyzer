# Database Architecture & Explanation

This document explains the lightweight, production-ready storage architecture used in the Resume Screening System. The system avoids traditional RDBMS (like PostgreSQL) in favor of a hybrid storage approach that prioritizes speed, portability, and semantic search capabilities.

## 🏗️ Storage Layers

The system uses three distinct layers for data persistence:

### 1. Structured Data (JSON Database)
**Location**: `backend/data/db/`
**File**: `jobs.json`, `resumes.json`, `matches.json`

The core application data is stored in thread-safe JSON files. 
- **Jobs**: Stores job descriptions, requirements (required/preferred skills, education, experience), and custom scoring weightage.
- **Resumes**: Stores resume metadata (filename, upload date) and the reference to the local file path.
- **Matches**: Stores the result of the AI matching process, including multi-dimensional scores (skills, experience, education, role similarity) and LLM-generated insights.

**Implementation**: `backend/app/storage/json_db.py` handles the CRUD operations with internal locking to prevent data corruption during concurrent access.

### 2. Unstructured Data (File Storage)
**Location**: `backend/data/uploads/{job_id}/`

The original resume files (PDF and DOCX) are stored in the filesystem.
- Files are organized by `job_id` for efficient cleanup.
- Each file is renamed to its unique `resume_id` to prevent filename collisions.

**Implementation**: `backend/app/storage/file_storage.py` manages file saving, validation, and deletion.

### 3. High-Dimensional Data (Vector Store)
**Location**: `backend/data/vector_store/`

To enable "Semantic Search" (matching by meaning, not just keywords), the system uses a **FAISS** (Facebook AI Similarity Search) index.
- **Embeddings**: Resume text is converted into 384-dimensional vectors using the `all-MiniLM-L6-v2` transformer model.
- **Job-Specific Indices**: Each job maintains its own FAISS index for high-speed similarity calculations.
- **Retrieval**: Used to calculate the "Role Similarity" score and semantic skills matching.

**Implementation**: `backend/app/vectorstore/faiss_store.py` manages the vector indices and integration with `sentence-transformers`.

## 🔄 Data Lifecycle

1. **Job Creation**: Data is written to `jobs.json`.
2. **Resume Upload**: 
   - File is saved to `data/uploads/`.
   - Metadata is saved to `resumes.json`.
   - Text is extracted, embedded, and added to the job's FAISS index in `data/vector_store/`.
3. **Matching**: 
   - Scores are calculated by comparing `jobs.json` requirements against extracted resume data and vector indices.
   - Result is saved to `matches.json`.
4. **Deletion**:
   - Deleting a resume removes the entry from `resumes.json`, deletes the file from `data/uploads/`, and removes the embedding from the FAISS index.

## 🚀 Scaling for Production

While this JSON + FAISS approach is excellent for development and medium-scale usage:
- **For Horizontal Scaling**: Replace JSON with **PostgreSQL**.
- **For Distributed Storage**: Replace local file storage with **AWS S3** or **Azure Blob Storage**.
- **For Distributed Similarity Search**: Replace local FAISS files with **Pinecone**, **Weaviate**, or **Elasticsearch**.
