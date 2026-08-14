# ConsultBae Data & AI Automation Assignment

## Overview

This project implements a data processing and AI automation pipeline for processing recruitment-related datasets.

The system:

1. Loads data from multiple CSV sources.
2. Inspects and cleans the data.
3. Normalizes the datasets into a consistent structure.
4. Stores the processed data in SQLite.
5. Exposes the data through a Flask REST API.
6. Uses n8n to orchestrate an AI classification workflow.
7. Uses a local Ollama LLM to classify people based on their skills.
8. Writes the generated classification back to the database.

---

## Architecture

```text
CSV Sources
    |
    v
Data Inspection
    |
    v
Data Cleaning & Normalization
    |
    v
SQLite Database
    |
    v
Flask REST API
    |
    v
n8n Workflow
    |
    v
Ollama / Qwen 0.6B
    |
    v
Skill Classification
    |
    v
Flask PATCH API
    |
    v
SQLite Database