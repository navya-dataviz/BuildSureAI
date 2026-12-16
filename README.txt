# BuildSure AI
### Agentic AI for Safety Monitoring with Construction Risk Analytics

**AI-Powered Construction Risk Intelligence, Safety Monitoring and Compliance Platform**

---

## 1. Project Overview

BuildSure AI is an Agentic AI-powered construction risk intelligence platform designed to improve construction-site safety through automated safety equipment detection, compliance assessment and risk analytics.

The platform uses computer vision and multiple intelligent agents to analyze construction-site images, identify safety violations, evaluate compliance and generate risk assessment reports.

The system aims to support proactive construction safety management by transforming visual site observations into actionable risk insights.

## 2. Project Objectives

- Detect construction workers and safety equipment using YOLO-based object detection.
- Identify missing Personal Protective Equipment (PPE).
- Evaluate construction-site safety compliance.
- Assess construction-related risks through intelligent agents.
- Generate safety, compliance and insurance risk insights.
- Provide an integrated dashboard for construction risk monitoring.

## 3. Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Computer Vision | YOLOv5 |
| Deep Learning | PyTorch |
| Web Framework | Streamlit |
| Data Processing | Pandas, NumPy |
| Visualization | Plotly |
| Development Environment | VS Code |
| Version Control | Git and GitHub |

## 4. Project Milestones

### Milestone 1 – Project Foundation and Environment Setup

- Established the project structure and development environment.
- Configured Python, virtual environment and required libraries.
- Identified and prepared the Construction Site Safety dataset.
- Organized training, validation and testing data.
- Established the foundation for AI-based construction safety monitoring.

### Milestone 2 – AI-Based Construction Safety Detection

- Integrated the YOLO-based object detection model.
- Implemented construction-site image analysis.
- Enabled detection of workers, safety equipment and potential PPE violations.
- Identified objects including hardhats, masks, safety vests, machinery and vehicles.
- Evaluated model predictions using object detection metrics.

### Milestone 3 – Safety Compliance and Risk Analytics

- Developed intelligent safety and compliance assessment components.
- Implemented PPE compliance evaluation.
- Integrated regulatory compliance assessment.
- Introduced insurance risk evaluation.
- Generated structured construction-site risk assessment results.
- Evaluated site-level safety and compliance indicators.

### Milestone 4 – Agentic AI Integration and Risk Intelligence Platform

- Integrated multiple intelligent agents for construction risk analysis.
- Implemented agent-based safety, compliance and risk evaluation workflows.
- Developed an overall construction risk assessment mechanism.
- Integrated safety, site, compliance and insurance risk indicators.
- Generated consolidated risk assessment reports.
- Developed an interactive Streamlit dashboard for presenting construction risk intelligence.

## 5. Key Features

- **AI-Based Object Detection:** Identifies workers, PPE and construction-site objects.
- **PPE Violation Detection:** Highlights missing safety equipment.
- **Safety Assessment:** Evaluates site safety conditions.
- **Compliance Analysis:** Assesses PPE compliance against configurable rules.
- **Risk Intelligence:** Combines multiple risk indicators.
- **Insurance Risk Assessment:** Provides prototype insurance risk insights.
- **Automated Reporting:** Generates structured risk assessment reports.
- **Interactive Dashboard:** Presents construction risk information in an accessible interface.

## 6. Dataset and AI Model

The project uses a Construction Site Safety dataset containing annotated construction-site images.

The object detection model recognizes the following classes:

- Hardhat
- Mask
- NO-Hardhat
- NO-Mask
- NO-Safety Vest
- Person
- Safety Cone
- Safety Vest
- Machinery
- Vehicle

The trained YOLOv5s model is used for construction-site object detection.

## 7. Project Structure

```text
Construction_Risk_Intelligence/
│
├── agents/
│   ├── Safety Agent
│   ├── Compliance Agent
│   └── Risk Assessment Agents
│
├── data/
│   └── raw/
│
├── outputs/
├── reports/
├── runs/
│
├── app.py
├── requirements.txt
├── README.md
└── .gitignore
```

*The structure above illustrates the main project components. Actual filenames and additional modules may vary.*

## 8. Installation and Execution

### Prerequisites

- Python 3.10 or above
- Git
- Visual Studio Code

### Step 1 – Clone the repository

```bash
git clone https://github.com/YOUR-USERNAME/BuildSure-AI.git
```

### Step 2 – Navigate to the project

```bash
cd BuildSure-AI
```

### Step 3 – Create a virtual environment

```bash
python -m venv venv
```

### Step 4 – Activate the environment

Windows:

```bash
venv\Scripts\activate
```

### Step 5 – Install dependencies

```bash
pip install -r requirements.txt
```

### Step 6 – Run the application

```bash
streamlit run app.py
```

The application will run locally, generally at:

`http://localhost:8501`

## 9. Project Scope and Limitations

- The current implementation is a prototype intended for construction safety monitoring and risk analysis.
- The application operates locally through Streamlit.
- Detection results depend on image quality and model performance.
- Compliance rules are configurable and do not constitute legal certification.
- Insurance risk scores are analytical estimates and not actual insurance underwriting decisions.
- The system does not claim to provide live IoT monitoring or production deployment.

## 10. Future Enhancements

- Real-time construction-site camera integration.
- Live IoT-based safety monitoring.
- Advanced agent collaboration and decision-making.
- Enhanced predictive construction risk analytics.
- Cloud-based deployment and scalability.
- Integration with external construction safety management systems.

## 11. Acknowledgements

This project was developed as part of the **Infosys Springboard Internship**.

Dataset acknowledgement: Construction Site Safety dataset, with applicable attribution under the CC BY 4.0 license.

---

**BuildSure AI – Making Construction Sites Safer Through Intelligent Risk Monitoring.**
