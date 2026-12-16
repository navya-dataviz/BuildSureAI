MILESTONE 1 - SITE RISK MONITORING PROTOTYPE

FILES
- app.py
- agents/site_risk_agent.py
- agents/__init__.py
- data/site_monitoring_sample.csv

COPY
Copy app.py into your existing Construction_Risk_Intelligence project root.
Copy the agents files into the existing agents folder (merge; do not delete other files).
Copy site_monitoring_sample.csv into the existing data folder (do not overwrite construction_safety.yaml).

REQUIRED EXISTING MODEL
runs/site_risk/yolov8n_full_training/weights/best.pt

INSTALL (only if an import is missing)
python -m pip install streamlit pandas plotly ultralytics pillow

RUN FROM PROJECT ROOT
python -m streamlit run app.py

FEATURES
- Multi-site overview with site/workers/hazard/high-risk/average score metrics
- Site selector
- Environmental risk rules using sample CSV readings
- YOLO image upload and inference using the existing best.pt
- Image-level PPE risk assessment and recommendations
- Explainable Site Risk Agent trace: Observe -> Analyse -> Decide -> Act
- CSV download

IMPORTANT LIMITATIONS
- Site monitoring CSV is illustrative sample data, not live sensor data.
- PPE detections are image-level and are not associated with individual workers.
- Risk weights and thresholds are prototype rules, not certified safety standards.
- This is a functional milestone demonstration, not a production-ready safety system.
