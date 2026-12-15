# Azure FinOps Cost Optimization Platform

## Overview

A Python-based FinOps dashboard for Azure cloud
cost analysis and optimization.

## Features

- Cloud cost analysis
- Subscription cost breakdown
- Service-level cost analysis
- Budget monitoring
- Cost forecasting
- Resource optimization recommendations
- Potential savings estimation
- CSV report download
- REST API endpoints

## Technology

- Python
- Flask
- Pandas-ready CSV data architecture
- Chart.js
- Bootstrap
- Azure FinOps concepts

## Run locally

Create virtual environment:

python -m venv .venv

Activate:

.venv\Scripts\activate

Install dependencies:

pip install -r requirements.txt

Start application:

python app.py

Open:

http://127.0.0.1:5000

## Run tests

python -m unittest discover -s tests -v

## API endpoints

GET /health

GET /api/summary

GET /api/recommendations

GET /api/forecast

GET /api/budget

GET /download/report.csv

## Disclaimer

The included billing data is synthetic.
Savings estimates are illustrative and are
not guaranteed Azure cost savings.