# RUSA Intelligence
## Enterprise Data Intelligence & Decision Support Platform

**RUSA Analytics | Demo 1**

RUSA Intelligence is an enterprise data intelligence and decision support platform designed to transform business data into meaningful insights through a unified analytics interface and AI-powered business interaction.

The platform integrates Databricks data processing, curated analytical datasets, Databricks Genie, and a Streamlit-based frontend to support business analysis across sales, products, customers, franchises, suppliers, and customer sentiment.

---

## 1. Project Overview

Organizations generate large volumes of business data across different operational areas. Extracting useful information from these datasets and translating it into meaningful business decisions can be challenging.

RUSA Intelligence addresses this challenge by bringing together:

- Structured business data.
- Multi-layer data engineering.
- Curated analytical datasets.
- AI-powered natural-language querying.
- Specialized AI-agent workflows.
- Interactive business analytics.
- Decision support capabilities.

The platform enables users to explore business information using natural-language questions and receive responses based on connected enterprise datasets.

## 2. Key Objectives

- Build a unified enterprise data intelligence platform.
- Integrate Databricks for data processing and analytics.
- Organize data through Bronze, Silver, and Gold layers.
- Enable natural-language business queries through Databricks Genie.
- Provide specialized AI workflows for different business tasks.
- Present business insights through an interactive frontend.
- Support evidence-based business decision-making.

## 3. Key Features

### 3.1 Enterprise Data Intelligence

Explore business performance across:

- Sales transactions.
- Product performance.
- Customer performance.
- Franchise performance.
- Supplier information.
- Customer review sentiment.

### 3.2 Databricks Integration

The platform uses Databricks as its data and intelligence environment.

The data workflow follows:

**Source Data → Bronze → Silver → Gold → Databricks Genie → Frontend**

### 3.3 AI Business Copilot

RUSA Copilot enables users to ask business questions using natural language.

Example questions:

- Which product generated the highest revenue?
- Show daily sales performance.
- What is the customer sentiment distribution?
- Which franchises have high negative sentiment?
- Show the top 10 customers by spending.
- Which franchises have the lowest revenue?

The Copilot sends questions to the connected Databricks Genie service and presents the returned responses in the application.

### 3.4 Specialized AI Agents

The platform includes four specialized workflows:

| Agent | Responsibility |
|---|---|
| Research Agent | Research business context and supporting information |
| Analysis Agent | Analyze business data and identify patterns |
| Writing Agent | Prepare business reports and executive summaries |
| Decision Support Agent | Organize evidence-based recommendations |

A rule-based routing mechanism selects the appropriate workflow based on the user's question.

These workflows use Databricks Genie conversations. They are specialized routed workflows, not independent autonomous agents collaborating with one another.

### 3.5 Advanced Analytics

The application includes business analytics capabilities such as:

- Daily sales performance.
- Product revenue comparisons.
- Franchise performance analysis.
- Customer performance analysis.
- Sentiment distribution.
- Business performance visualizations.
- Forecasting and analytical exploration.

Forecasting and advanced analytical outputs should be interpreted according to the available data and the validation status of each feature.

## 4. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development and business logic |
| Streamlit | Interactive frontend |
| Databricks | Data engineering and analytics environment |
| Databricks Genie | Natural-language business intelligence |
| SQL | Data querying and analytical transformations |
| Pandas | Data processing and manipulation |
| Plotly | Interactive data visualizations |
| CSS | Frontend styling and branding |

## 5. System Architecture

The platform follows a layered data architecture.

1. **Data Source Layer:** Business datasets used for the demonstration.
2. **Bronze Layer:** Initial ingested data.
3. **Silver Layer:** Prepared and refined datasets.
4. **Gold Layer:** Business-ready analytical tables.
5. **Intelligence Layer:** Databricks Genie accesses the curated data.
6. **Application Layer:** Streamlit presents insights and AI-powered interactions.

See [ARCHITECTURE.md](ARCHITECTURE.md) for the detailed architecture and data flow.

## 6. Dataset Overview

The demonstration uses RUSA Bakehouse sample business data.

| Dataset | Records |
|---|---:|
| Sales Transactions | 3,333 |
| Customers | 300 |
| Franchises | 48 |
| Suppliers | 27 |
| Customer Reviews | 204 |

### Data Layers and Tables

**Source and Bronze/Silver datasets**

- sales_transactions
- sales_customers
- sales_franchises
- sales_suppliers
- bronze_customer_reviews
- silver_customer_reviews

**Gold analytical datasets**

- gold_daily_sales
- gold_product_performance
- gold_franchise_performance
- gold_customer_performance
- gold_supplier_performance
- gold_franchise_sentiment

**Workspace schema:** `workspace.demo1_data_ai`

### Data Periods

- Sales transactions: May 1–17, 2024.
- Customer reviews: May 20–31, 2024.

The sales and review periods are separate. Their comparison does not establish direct correlation or causation between sentiment and sales.

## 7. Verified Demonstration Metrics

The following figures represent the demonstration dataset:

| Metric | Value |
|---|---:|
| Total Revenue | $66,471 |
| Sales Transactions | 3,333 |
| Quantity Sold | 22,157 |
| Average Transaction Value | $19.94 |
| Customer Reviews | 204 |
| Negative Reviews | 122 |
| Positive Reviews | 52 |
| Neutral Reviews | 30 |

These figures describe the supplied sample dataset and should not be interpreted as actual commercial business performance.

## 8. Project Structure

The confirmed primary application files include:

```text
RUSA_Enterprise_Data_Intelligence_Demo1/
│
├── app.py
├── requirements.txt
│
├── styles/
│   └── theme.css
│
├── README.md
├── ARCHITECTURE.md
│
└── .streamlit/
    └── secrets.toml
```

Additional project directories and assets should be documented here according to the actual project folder contents.

**Security:** The `secrets.toml` file is local configuration and must never be included in a public repository or shared submission archive.

## 9. Installation and Setup

### Prerequisites

- Python 3.10 or a compatible version supported by the installed dependencies.
- Databricks workspace access.
- Databricks Genie space configured with the required datasets.
- Valid Databricks credentials.

### Step 1: Clone or obtain the project

Place the project folder on your local machine.

### Step 2: Open the project directory

```powershell
cd RUSA_Enterprise_Data_Intelligence_Demo1
```

### Step 3: Create a virtual environment

```powershell
python -m venv .venv
```

### Step 4: Activate the environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 5: Install dependencies

```powershell
pip install -r requirements.txt
```

### Step 6: Configure Databricks credentials

Create a local Streamlit secrets file at:

`.streamlit/secrets.toml`

Configure:

```toml
DATABRICKS_HOST = "https://your-workspace-host"
DATABRICKS_TOKEN = "your-databricks-token"
GENIE_SPACE_ID = "your-genie-space-id"
```

Use your actual workspace values. Never commit real credentials to source control.

### Step 7: Run the application

```powershell
streamlit run app.py
```

The application will open in your browser using the local Streamlit server.

## 10. Databricks Genie Configuration

The application connects to a configured Databricks Genie space.

**Genie Space:** `Enterprise_Data_AI_Copilot`

The Genie space should have access to the required curated Gold datasets and the configured Silver customer-review sentiment dataset.

The application uses the Databricks Genie conversation workflow to submit questions and retrieve responses.

Connection configuration must be valid before live Copilot queries can execute.

## 11. Application Workflow

1. Open the RUSA Intelligence application.
2. Navigate to the Business Conversation section.
3. Select a suggested business question or enter a custom question.
4. Submit the question.
5. The Copilot classifies the question into an appropriate specialized workflow.
6. The selected workflow sends its prompt to Databricks Genie.
7. The application displays the returned response.
8. Users can start a new conversation when required.

## 12. Security and Data Handling

- Databricks credentials are stored in local Streamlit secrets.
- Credentials must not be committed to source control.
- Access to Databricks data depends on the configured workspace permissions.
- Business responses should be interpreted using the available source datasets.
- The application should not expose access tokens or confidential connection information.

## 13. Data Limitations

- The platform currently demonstrates functionality using sample RUSA Bakehouse data.
- Sales information is available for May 1–17, 2024.
- Customer reviews are available for May 20–31, 2024.
- Sentiment classification is based on basic Python word-list classification.
- The sentiment dataset does not establish a causal relationship with sales.
- Pre-aggregated Gold datasets must be interpreted according to their aggregation level.
- Forecasting and advanced analytical outputs require appropriate validation before business-critical use.

## 14. Future Enhancements

Potential future improvements include:

- Enhanced autonomous agent orchestration.
- Expanded enterprise data-source integrations.
- SAP integration.
- Advanced anomaly detection.
- Improved forecasting and predictive analytics.
- Role-based access control.
- Production deployment and monitoring.
- Expanded business reporting capabilities.

These are potential enhancements, not claims that all capabilities are currently implemented.

## 15. Project Information

**Project:** RUSA Intelligence  
**Organization:** RUSA Analytics  
**Demo:** Enterprise Data Intelligence Platform — Demo 1  
**Frontend:** Streamlit  
**Data Platform:** Databricks  
**AI Intelligence:** Databricks Genie

---

*RUSA Intelligence — Turning Enterprise Data into Business Intelligence.*