
# PlacementGate

AI-Powered Placement Eligibility Automation System

## Overview

PlacementGate is an AI-powered backend automation system
designed to simplify the college placement eligibility
screening process.

It automates job description analysis, college placement
policy verification, and student eligibility matching
using LLMs, RAG, and Python.

## Problem Statement

College placement coordinators manually analyse company
job descriptions, verify eligibility requirements, and
filter eligible students. This process is time-consuming
and can lead to human errors.

PlacementGate aims to reduce this manual effort through
intelligent automation while keeping important decisions
under human supervision.

## Key Features

- Automated job description extraction
- Gemini-powered requirement extraction
- RAG-based college policy verification
- Gmail integration for job description emails
- Google Sheets integration for review and approval
- Automated student eligibility matching
- Final shortlist generation
- Gmail draft creation
- Human-in-the-loop approval

## Technology Stack

- Python
- Gemini API
- Pydantic
- ChromaDB
- Gmail API
- Google Sheets API
- SQLite
- Pytest
- Docker
- GitHub Actions

## Project Status

Under development.

## Security

- API keys and credentials are not committed.
- Student information is not sent to the LLM.
- Synthetic student data is used for development.
- Final placement communication requires human approval.
