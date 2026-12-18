# RUSA Intelligence
## System Architecture and Technical Design

**RUSA Analytics | Enterprise Data Intelligence Platform — Demo 1**

---

## 1. Architecture Overview

RUSA Intelligence follows a layered enterprise data intelligence architecture that integrates data engineering, analytical processing, AI-powered business intelligence, and an interactive frontend.

The architecture separates data ingestion, transformation, analytical preparation, intelligence services, and user interaction.

The main architecture flow is:

**Data Sources → Bronze → Silver → Gold → Databricks Genie → Streamlit Application**

---

## 2. High-Level System Architecture

```mermaid
flowchart TD
    A["RUSA Bakehouse Sample Business Data"]

    subgraph DATA["Databricks Data Engineering"]
        B["Bronze Layer<br/>Initial Ingested Data"]
        C["Silver Layer<br/>Refined and Prepared Data"]
        D["Gold Layer<br/>Curated Business Analytics"]
    end

    subgraph AI["Intelligence Layer"]
        E["Databricks Genie<br/>Enterprise_Data_AI_Copilot"]
        F["Rule-Based Agent Router"]
        G["Research Agent"]
        H["Analysis Agent"]
        I["Writing Agent"]
        J["Decision Support Agent"]
    end

    subgraph APP["Application Layer"]
        K["Streamlit Frontend"]
        L["Business Conversation"]
        M["Analytics and Visualizations"]
        N["Intelligence Workspace"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    K --> F
    F --> G
    F --> H
    F --> I
    F --> J
    G --> E
    H --> E
    I --> E
    J --> E
    E --> K
    K --> L
    K --> M
    K --> N
```

---

## 3. Data Source Layer

The demonstration uses RUSA Bakehouse sample business data.

The source datasets represent:

- Sales transactions.
- Customers.
- Franchises.
- Suppliers.
- Customer reviews.

These datasets provide the business information required for downstream analytical processing.

---

## 4. Bronze Layer — Data Ingestion

The Bronze layer contains the initially ingested business datasets.

Its purpose is to establish the initial data foundation for downstream processing.

Datasets include:

- sales_transactions
- sales_customers
- sales_franchises
- sales_suppliers
- bronze_customer_reviews

The Bronze layer preserves the ingested source information for further preparation.

---

## 5. Silver Layer — Data Refinement

The Silver layer contains prepared and refined datasets.

Its responsibilities include:

- Data preparation.
- Consistent dataset structures.
- Improved analytical usability.
- Customer-review sentiment preparation.

The demonstration includes:

- silver_customer_reviews

Customer review sentiment is classified using a basic Python word-list approach.

The classification is intended for demonstration and is not equivalent to a sophisticated trained sentiment model.

---

## 6. Gold Layer — Business Analytics

The Gold layer contains curated business-ready datasets designed for analytical queries and reporting.

The platform includes six Gold datasets:

| Gold Dataset | Purpose |
|---|---|
| gold_daily_sales | Daily sales performance |
| gold_product_performance | Product-level revenue and performance |
| gold_franchise_performance | Franchise-level performance |
| gold_customer_performance | Customer-level performance |
| gold_supplier_performance | Supplier information and performance |
| gold_franchise_sentiment | Franchise-level review sentiment |

These tables provide the analytical foundation for Databricks Genie and business insights.

Gold datasets may contain pre-aggregated measures. Their existing aggregation levels must be respected to avoid incorrect summations or averaging.

---

## 7. Intelligence Layer — Databricks Genie

Databricks Genie provides the natural-language business intelligence interface connected to the curated data.

**Configured Genie Space:** `Enterprise_Data_AI_Copilot`

The Genie environment is configured with the required Gold analytical resources and the Silver customer-review sentiment resource.

### Responsibilities

- Receive business questions.
- Interpret natural-language requests.
- Query connected analytical datasets.
- Return business information.
- Support interactive data exploration.

### Example Business Questions

- Which product generated the highest revenue?
- What is the total revenue?
- Which franchise has the highest revenue?
- Show daily sales performance.
- Which franchises have the highest negative review rates?

The application uses the Databricks Genie conversation API to submit questions and retrieve responses.

---

## 8. AI Agent Routing Architecture

RUSA Intelligence includes four specialized AI workflows.

A rule-based routing function identifies the likely intent of the user's question and selects the appropriate workflow.

### Agent Responsibilities

| Agent | Primary Responsibility |
|---|---|
| Research Agent | Business research and supporting context |
| Analysis Agent | Business data analysis and patterns |
| Writing Agent | Business reports and executive summaries |
| Decision Support Agent | Evidence-based business decision support |

### Routing Process

```mermaid
flowchart TD
    A["User Business Question"]
    B["RUSA Copilot"]
    C["Rule-Based Intent Classification"]

    D["Research Agent"]
    E["Analysis Agent"]
    F["Writing Agent"]
    G["Decision Support Agent"]

    H["Databricks Genie"]
    I["Retrieve Response"]
    J["Display Response in Streamlit"]

    A --> B
    B --> C

    C --> D
    C --> E
    C --> F
    C --> G

    D --> H
    E --> H
    F --> H
    G --> H

    H --> I
    I --> J
```

### Routing Logic

The routing mechanism uses question keywords and intent patterns.

Examples:

- Research-related requests are routed to the Research Agent.
- Analytical requests are routed to the Analysis Agent.
- Report-generation requests are routed to the Writing Agent.
- Recommendation and business-action requests are routed to the Decision Support Agent.

Questions that do not match the specialized routing rules are handled by the Analysis Agent as the default workflow.

Each workflow maintains its own Genie conversation identifier.

**Architecture clarification:** The four agents are specialized rule-based workflows that use Databricks Genie. This implementation does not represent autonomous multi-agent collaboration or independent agent-to-agent communication.

---

## 9. Application Layer — Streamlit Frontend

The Streamlit application provides the user-facing interface.

The frontend is responsible for collecting user questions, displaying responses, and presenting business analytics.

### Main Application Components

**Business Conversation**

- User question input.
- Suggested business questions.
- Conversation history.
- New Chat functionality.
- Clear Conversation functionality.

**Intelligence Workspace**

- Data Intelligence.
- Multi-Agent Intelligence.
- Advanced Analytics.

**Specialized AI Agents**

- Research Agent.
- Analysis Agent.
- Writing Agent.
- Decision Support Agent.

**Analytics and Visualizations**

- Business performance metrics.
- Sales analysis.
- Product comparisons.
- Franchise insights.
- Customer performance.
- Sentiment analytics.
- Interactive Plotly visualizations.

### Frontend Styling

The application follows the RUSA Analytics visual identity:

- Primary red: `#EF233C`
- Dark navy: `#071225`
- Card navy: `#0E203B`
- White: `#F8FAFC`

The interface uses custom CSS for styling and Plotly for interactive charts.

---

## 10. End-to-End Query Execution

The business question execution process follows these stages:

1. The user enters a question in the Streamlit application.
2. The Copilot receives the question.
3. The routing function evaluates the question's intent.
4. The appropriate specialized workflow is selected.
5. A workflow-specific prompt is prepared.
6. The prompt is submitted to Databricks Genie.
7. Genie processes the request using its connected data resources.
8. The response is returned to the application.
9. Streamlit displays the response in the conversation interface.

If execution fails, the application displays an error message rather than treating the request as a successful response.

---

## 11. Configuration and Connectivity

The application uses the following configuration values:

| Configuration | Purpose |
|---|---|
| DATABRICKS_HOST | Databricks workspace endpoint |
| DATABRICKS_TOKEN | Authentication token |
| GENIE_SPACE_ID | Configured Genie space identifier |

These values are maintained in Streamlit secrets.

The Genie connection depends on valid credentials, workspace permissions, and an accessible Genie space.

---

## 12. Data Governance and Analytical Considerations

The following considerations are important when interpreting platform outputs:

- Gold datasets may be pre-aggregated.
- Existing averages should not be re-averaged without an appropriate weighting method.
- Franchise identifiers should be used consistently when joining franchise datasets.
- Sales data covers May 1–17, 2024.
- Customer review data covers May 20–31, 2024.
- The separate date windows do not establish direct sentiment-to-sales causation.
- Sentiment classification is based on a basic word-list method.
- Business recommendations should be supported by available evidence.
- Missing information should be identified rather than invented.

---

## 13. Security Architecture

The application uses local Streamlit secrets to hold sensitive Databricks connection details.

Security considerations:

- Do not expose Databricks tokens in application code.
- Do not commit secrets files to public source control.
- Use authorized Databricks workspace credentials.
- Apply appropriate workspace and data access permissions.
- Avoid including confidential connection information in screenshots or demonstrations.

---

## 14. Architecture Summary

RUSA Intelligence integrates five major capabilities:

1. **Data Engineering:** Bronze, Silver, and Gold data organization.
2. **Business Analytics:** Curated analytical datasets.
3. **AI Intelligence:** Databricks Genie natural-language querying.
4. **Specialized Workflows:** Four rule-based AI-agent workflows.
5. **Frontend Experience:** Streamlit-based enterprise intelligence interface.

Together, these components create a unified platform for business data exploration, analytical understanding, and evidence-based decision support.

---

**Project:** RUSA Intelligence  
**Organization:** RUSA Analytics  
**Demo:** Enterprise Data Intelligence Platform — Demo 1

*RUSA Intelligence — Turning Enterprise Data into Business Intelligence.*