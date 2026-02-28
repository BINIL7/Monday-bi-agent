# Business AI Agent

Live founder-level business intelligence powered by Monday.com.



## Overview

Business AI Agent is a Streamlit-based intelligent analytics assistant that connects live to Monday.com boards and answers high-level business questions such as:

- Total revenue
- Revenue summary
- Pipeline summary
- Sector performance
- Work orders summary

The system performs real-time API calls, cleans messy business data, and generates structured founder-level insights.



## Key Features

## Live API Integration
- Connects directly to Monday.com GraphQL API
- No preloaded or cached data
- Every query triggers a live API call

## Data Cleaning & Resilience
Handles messy business data including:
- currency symbols
- Commas in numeric values
- Missing or invalid numeric entries
- Null values

All numeric fields are safely converted before calculations.

## Business Intelligence Capabilities
- Total revenue across Deals and Work Orders boards
- Pipeline deal count and total pipeline value
- Sector-wise revenue performance
- Work orders summary
- Cross-board aggregation

## Agent Action Visibility
Displays visible API call trace during execution:

Agent Action → Calling Monday API for board: XXXXX


## Architecture Flow

User Question  
→ Intent Detection (Rule-Based)  
→ Live Monday API Call  
→ Data Cleaning  
→ Business Aggregation  
→ Structured Output


## Supported Queries

Example queries:

- What is total revenue?
- Show revenue summary
- Pipeline summary
- Show sector performance
- Work orders summary


## Error Handling

- API failure handling
- Empty board protection
- Missing column detection
- Graceful fallback responses

## Run The Application
streamlit run app.py

## Tech Stack

- Python
- Streamlit
- Pandas
- Monday.com GraphQL API


## Design Decisions

- Rule-based intent detection for deterministic and reliable output
- Live API call per query (as required by assignment)
- Automatic data normalization before aggregation
- Transparent agent workflow

## Author

Binil  

AI Engineer Technical Assignment Submission
