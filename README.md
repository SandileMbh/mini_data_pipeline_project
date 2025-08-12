# Crypto Price Data Pipeline

## Overview
This is a **scheduled ETL pipeline** that:
- Fetches **real-time Bitcoin & Ethereum prices** from the CoinGecko API
- Cleans and stores the data in a SQLite database
- Tracks **historical prices over time**
- Sends **email alerts** if Bitcoin drops more than 5% in 24 hours
- Generates a **price trend chart** from stored data
- Can be **automated with Prefect** for daily runs

---

## Features
Real API data from CoinGecko
Historical price tracking
Price drop alerts via email 
Visual price trend plotting
Easy automation with Prefect

--- 

## Installation
```bash
git clone https://github.com/SandileMbh/crypto_data_pipeline.git
cd crypto_data_pipeline
pip install - requirements.txt